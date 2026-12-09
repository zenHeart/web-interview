#!/usr/bin/env python3
"""抓取指定牛客帖：两种 URL 形态都试，带 cache-busting，按 title+体积判定成败。

对应 SKILL.md 坑 139/140/141/143：
- 坑 139/140：形态按帖而异，feed/main/detail 与 discuss 都必须试；先 curl 探活再决定。
- 坑 121/143：必须加 cache-busting + Cache-Control，否则边缘缓存会把别的帖返回给你。
- 坑 140：抓到 127KB~293KB 且 title 是目标帖标题才算成功。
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


def content_of(html: str):
    """取 content 字段（坑 140：可能出现多次，需按 title 判定后取最长的一份）。"""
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
    return {"url": url, "http": code, "size": int(size) if size.isdigit() else 0,
            "title": title, "path": str(dst),
            "content_len": len(content_of(html)), "html_len": len(html)}


def fetch_post(pid: str, forms=None, gap=8):
    forms = forms or [f"/feed/main/detail/{pid}", f"/discuss/{pid}"]
    for form in forms:
        url = f"https://www.nowcoder.com{form}?t={time.time_ns()}"
        r = try_url(url, f"{pid}_{form.strip('/').replace('/', '_')}")
        if r and r["size"] > 100000 and "找工作神器" not in r["title"]:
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
