#!/usr/bin/env python3
"""抓取指定牛客帖：两种 URL 形态都试，带 cache-busting，按 title+体积判定成败。

对应 SKILL.md 坑 139/140/141/143/157/158：
- 坑 139/140：形态按帖而异，feed/main/detail 与 discuss 都必须试；先 curl 探活再决定。
- 坑 121/143：必须加 cache-busting + Cache-Control，否则边缘缓存会把别的帖返回给你。
- 坑 140：抓到 127KB~293KB 且 title 是目标帖标题才算成功。
- 坑 157：**正文只能取 `prefetchData[*].ssrCommonData.contentData`**，不能取「最长的
  content 字段」——页面里还有 `similarRecommend[i].momentData`（相关推荐帖的正文），
  取最长会拿到**别的帖子的正文**（实测把 2022 年的无关帖当成本帖正文）。
- 坑 158：`/feed/main/detail/<id>` 对多数 id 返回**同一个通用壳页**（title 是
  「牛客网 - 找工作神器…」，各 id 体积完全相同），必须按 title 拒掉并改用 /discuss/。
"""
import re
import subprocess
import sys
import time
import json
from pathlib import Path

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
OUT = Path("/tmp/ncposts")
OUT.mkdir(parents=True, exist_ok=True)

GENERIC_SHELL_TITLE = "找工作神器"


def _initial_state(html: str):
    """抽出 window.__INITIAL_STATE__ 的 JSON 对象文本。"""
    marker = "window.__INITIAL_STATE__"
    if marker not in html:
        return None
    i = html.index(marker)
    j = html.index("=", i) + 1
    k = j
    while k < len(html) and html[k] in " \t\r\n":
        k += 1
    if k >= len(html) or html[k] != "{":
        return None
    depth = 0
    instr = False
    esc = False
    for p in range(k, len(html)):
        ch = html[p]
        if instr:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                instr = False
            continue
        if ch == '"':
            instr = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                try:
                    return json.loads(html[k:p + 1])
                except Exception:
                    return None
    return None


def content_of(html: str, title: str = ""):
    """取**本帖自己的**正文（坑 157 / 158）。

    唯一可靠入口：`prefetchData[*].ssrCommonData.contentData`，其 `title` 与页面
    `<title>`（去掉「_牛客网」后缀）一致。取最长的 content 字段是错的——页面里
    `similarRecommend[i].momentData` 是**相关推荐帖**的正文，常常更长。

    边界：**`contentData` 存在但 `content` 为空** = 帖子正文已被删除 / 不可见
    （`contentData.showMessage.message` 是「内容不存在」）。此时**返回空串**，
    绝不能退回「取全页最长的 content 字段」——那会把推荐帖的正文当成本帖正文。
    """
    st = _initial_state(html)
    if st is not None:
        pd = st.get("prefetchData")
        entries = list(pd.values()) if isinstance(pd, dict) else (pd or [])
        candidates = []
        has_content_data = False
        for entry in entries:
            if not isinstance(entry, dict):
                continue
            sc = entry.get("ssrCommonData") or {}
            cd = sc.get("contentData")
            if isinstance(cd, dict):
                has_content_data = True
                if isinstance(cd.get("content"), str) and cd["content"]:
                    candidates.append(cd)
        if candidates:
            norm = (title or "").replace("_牛客网", "").strip()
            for cd in candidates:
                if norm and (cd.get("title") or "").strip() == norm:
                    return cd["content"]
            # title 对不上时，取 contentData 里最长的一份（仍远优于全页取最长）
            return max(candidates, key=lambda c: len(c["content"]))["content"]
        if has_content_data:
            return ""  # 正文已删除 / 不可见

    best = ""
    for m in re.finditer(r'"content":"((?:[^"\\]|\\.)*)"', html):
        raw = m.group(1)
        try:
            val = json.loads('"' + raw + '"')
        except Exception:
            continue
        if len(val) > len(best):
            best = val
    return best


def try_url(url: str, tag: str):
    dst = OUT / f"{tag}.html"
    cmd = ["curl", "-sL", "-A", UA, "-H", "Cache-Control: no-cache",
           "--max-time", "45", "-o", str(dst), "-w", "%{http_code} %{size_download}", url]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=70)
        code, size = (r.stdout.strip().split() + ["?", "?"])[:2]
    except subprocess.TimeoutExpired:
        return None
    html = dst.read_text(encoding="utf-8", errors="replace") if dst.exists() else ""
    tm = re.search(r"<title>(.*?)</title>", html, re.S)
    title = re.sub(r"<[^>]+>", "", tm.group(1)).strip() if tm else ""
    body = content_of(html, title)
    return {"url": url, "http": code, "size": int(size) if size.isdigit() else 0,
            "title": title, "path": str(dst),
            "content_len": len(body), "html_len": len(html),
            "body_head": body[:120]}


def fetch_post(pid: str, forms=None, gap=8):
    forms = forms or [f"/feed/main/detail/{pid}", f"/discuss/{pid}"]
    r = None
    for form in forms:
        url = f"https://www.nowcoder.com{form}?t={time.time_ns()}"
        r = try_url(url, f"{pid}_{form.strip('/').replace('/', '_')}")
        # 坑 158：通用壳页体积也可能 > 100000，只能靠 title 识别
        if r and r["size"] > 100000 and GENERIC_SHELL_TITLE not in r["title"]:
            return r
        time.sleep(gap)
    return r


if __name__ == "__main__":
    ids = json.loads(sys.argv[1])
    out = []
    for i, pid in enumerate(ids):
        r = fetch_post(pid)
        out.append(r or {})
        print(f"[{i+1}/{len(ids)}] {pid} -> http={r.get('http')} size={r.get('size')} "
              f"title={r.get('title','')[:50]!r} content_len={r.get('content_len')}", flush=True)
        time.sleep(6)
    Path("/tmp/ncposts/results.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
