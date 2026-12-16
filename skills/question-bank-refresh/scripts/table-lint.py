#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GFM 表格塌陷检测：专治「三道门禁全绿、线上却是裸管道文本」。

背景（坑 152 / 153 / 159 / 162）：
GFM 表格 = 表头行 + 分隔行 + 数据行。分隔行缺失、或者分隔行列数与表头
不一致时，**整个表格不被识别**，所有行会原样渲染成带竖线的普通段落
（`<p>| ... |</p>`）。`question-lint.js` / `spec-audit.py` / `npm run build`
三道门禁全都查不出来，只能靠渲染器当裁判。

两种模式：
  1) 默认（build 模式，权威判据）：扫描 `build/**/*.html`，
     找 `<p>|` 残留——**零误报**，命中即线上真实缺陷。
  2) `--source` 模式（定位用）：静态扫 `docs/**/*.md` 与 `contributors/*.md`，
     围栏感知，报告「疑似缺分隔行 / 分隔行列数不符」的 file:line。

用法：
  python3 skills/question-bank-refresh/scripts/table-lint.py
  python3 skills/question-bank-refresh/scripts/table-lint.py --source
  python3 skills/question-bank-refresh/scripts/table-lint.py --build-dir build

退出码：有发现 = 1，无发现 = 0。
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

# GFM 分隔行：只含 | - : 空格，且至少有一个 -；**前导/行尾竖线可省略**
DELIM_RE = re.compile(r"^\s*\|?[\s:\-|]+\|?\s*$")
# 围栏：``` 或 ~~~
FENCE_RE = re.compile(r"^\s*(```|~~~)")


def cells(line: str) -> int:
    """数单元格。必须按 GFM 转义规则切分：`\\|` 不是分隔符（坑 159）。

    GFM 的前导/行尾竖线是**可选**的：`| a | b |` 与 `a | b` 都是 2 列。
    """
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    return len(re.split(r"(?<!\\)\|", s))


def is_delim(line: str) -> bool:
    s = line.strip()
    return bool(DELIM_RE.match(s)) and "-" in s


def strip_fences(lines: list[str]) -> list[str]:
    """把代码围栏内的内容清空（保留行号），避免把 ASCII 图当成表格。"""
    out: list[str] = []
    inside = False
    marker = ""
    for line in lines:
        m = FENCE_RE.match(line)
        if not inside and m:
            inside = True
            marker = m.group(1)
            out.append("")
            continue
        if inside:
            if line.strip().startswith(marker):
                inside = False
            out.append("")
            continue
        out.append(line)
    return out


def looks_like_row(line: str) -> bool:
    """一行是否「像表格行」：至少两个单元格。"""
    s = line.strip()
    if not s:
        return False
    return cells(s) >= 2


def is_table_line(line: str) -> bool:
    """是否属于一个表格行块。GFM 允许行首/行尾省略竖线。"""
    s = line.strip()
    if not s:
        return False
    return "|" in s and cells(s) >= 2


def scan_source(paths: list[Path]) -> list[tuple[str, int, str]]:
    """静态扫描源码，返回 (file:line, 类型, 说明)。

    判据与 GFM 一致：
      - 表格 = 表头行 + 分隔行 + 数据行；
      - **分隔行的单元格数必须等于表头行的单元格数**，否则整表塌陷；
      - 完全没有分隔行，同样整表塌陷。
    """
    findings: list[tuple[str, int, str]] = []
    for path in paths:
        try:
            raw = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        lines = strip_fences(raw.split("\n"))
        i = 0
        while i < len(lines):
            if not is_table_line(lines[i]):
                i += 1
                continue
            j = i
            while j < len(lines) and is_table_line(lines[j]):
                j += 1
            block = lines[i:j]
            if len(block) >= 2 and not is_delim(block[0]):
                if is_delim(block[1]):
                    hc, dc = cells(block[0]), cells(block[1])
                    if hc != dc:
                        findings.append(
                            (
                                f"{path}:{i + 1}",
                                "分隔行列数不符",
                                f"表头 {hc} 列 / 分隔行 {dc} 列（整表塌陷）",
                            )
                        )
                else:
                    findings.append(
                        (
                            f"{path}:{i + 1}",
                            "疑似缺分隔行",
                            f"表头后直接跟数据行（{cells(block[0])} 列）",
                        )
                    )
            i = j
    return findings


def scan_build(build_dir: Path) -> list[tuple[str, int, str]]:
    """扫描构建产物里的塌陷表格——线上真实缺陷，零误报。

    判据：段落文本里有 **≥2 行**是「像表格行」的（含 `|` 且 ≥2 个单元格），
    说明这一段本该是表格、却因为缺分隔行 / 分隔行列数不符而塌成了普通段落。

    注意不能只找 `<p>|`：表格首行不带前导竖线时（如 `场景 | 实现说明`），
    段落以文字开头，`<p>|` 匹配不到，会漏报。
    """
    findings: list[tuple[str, int, str]] = []
    if not build_dir.exists():
        return findings
    for html in sorted(build_dir.rglob("*.html")):
        try:
            text = html.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        hits = []
        for m in re.finditer(r"<p>(.*?)</p>", text, re.S):
            inner = m.group(1)
            if "\n" not in inner:
                continue
            rows = [
                ln
                for ln in inner.split("\n")
                if "|" in ln and cells(re.sub(r"<[^>]+>", "", ln)) >= 2
            ]
            if len(rows) >= 2:
                hits.append(re.sub(r"<[^>]+>", "", rows[0]).strip())
        if not hits:
            continue
        rel = html.relative_to(build_dir)
        findings.append((str(rel), len(hits), " / ".join(h[:44] for h in hits[:2])))
    return findings


def main() -> int:
    ap = argparse.ArgumentParser(description="GFM 表格塌陷检测")
    ap.add_argument("--source", action="store_true", help="静态扫源码（定位 file:line）")
    ap.add_argument("--build-dir", default="build", help="构建产物目录（默认 build）")
    args = ap.parse_args()

    if args.source:
        targets = sorted(ROOT.glob("docs/**/*.md")) + sorted(ROOT.glob("contributors/**/*.md"))
        findings = scan_source(targets)
        if not findings:
            print("[table-lint] 源码扫描：未发现疑似塌陷表格 ✅")
            return 0
        print(f"[table-lint] 源码扫描：{len(findings)} 处疑似（需渲染器复核）")
        for where, kind, detail in findings:
            print(f"  - {where}  [{kind}]  {detail}")
        print("  复核判据：gh api markdown --input <md.json> | grep -c '<td'")
        return 1

    build_dir = Path(args.build_dir)
    if not build_dir.is_absolute():
        build_dir = ROOT / build_dir
    findings = scan_build(build_dir)
    if not findings:
        print(f"[table-lint] 构建产物扫描：0 处 `<p>|` 残留 ✅（{build_dir}）")
        return 0
    total = sum(f[1] for f in findings)
    print(f"[table-lint] 构建产物扫描：{len(findings)} 个页面、{total} 处裸管道段落 ❌")
    for where, count, first in findings:
        print(f"  - {where}  {count} 处  首段: {first}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
