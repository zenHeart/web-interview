#!/usr/bin/env python3
"""牛客搜索页抓取：多关键词 -> (id, url形态, 标题, 预览正文)。

要点（对应 SKILL.md 坑 63/67/73/76/77/124/131/139）：
- 坑 139：URL 形态按帖而异，必须记录搜索页给的 href 形态（feed/main/detail 或 discuss）。
- 坑 131：标题在前、容器在后，按 DOM 位置配对；容器 id = feed-(dynamic|post)-content-<id>。
- 坑 76：预览正文在 <a class="feed-text ..."> 内的 <div class="placeholder-text">。
- 坑 77/124：跨关键词必须全局去重。
- 坑 121/139：必须加 cache-busting 查询串 + Cache-Control，否则拿到别的帖。
"""
import re
import subprocess
import sys
import time
import json
import os
from pathlib import Path

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
OUT = Path("/tmp/ncsearch")
OUT.mkdir(parents=True, exist_ok=True)

TITLE_RE = re.compile(
    r'<a href="(/[a-z/]*?(?:feed/main/detail|discuss)/([0-9a-zA-Z]+))\?sourceSSR=search"'
    r'[^>]*class="tw-cursor-pointer (?:dy|po)"[^>]*>(.*?)</a>', re.S)
CONTAINER_RE = re.compile(r'id="feed-(?:dynamic|post)-content-([0-9a-z]+)"')
PLACEHOLDER_RE = re.compile(r'class="placeholder-text[^"]*"[^>]*>(.*?)</div>', re.S)
DATE_RE = re.compile(r'show-time[^>]*>\s*([0-9]{2}-[0-9]{2}(?:\s+[0-9:]{2,5})?)')


def strip_tags(s: str) -> str:
    s = re.sub(r"<br\s*/?>", "\n", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = (s.replace("&nbsp;", " ").replace("&amp;", "&").replace("&lt;", "<")
          .replace("&gt;", ">").replace("&quot;", '"').replace("&#39;", "'"))
    return re.sub(r"[ \t]+", " ", s).strip()


def parse(html: str):
    """按 DOM 位置配对标题与预览容器（坑 131）。"""
    titles = list(TITLE_RE.finditer(html))
    conts = list(CONTAINER_RE.finditer(html))
    out = []
    for t in titles:
        pid = t.group(2)
        form = t.group(1)
        title = strip_tags(t.group(3))
        # 找同 id 的容器（必须在标题之后）
        cont = None
        for c in conts:
            if c.group(1) == pid and c.start() > t.start():
                cont = c
                break
        if cont is None:
            continue
        # 容器区间：从 container 起点到下一个标题或下一个容器
        nxt = [x.start() for x in titles if x.start() > cont.start()]
        end = min(nxt) if nxt else len(html)
        seg = html[cont.start():end]
        ph = PLACEHOLDER_RE.search(seg)
        preview = strip_tags(ph.group(1)) if ph else ""
        if not preview:
            # 兜底：抓 feed-text 块
            ft = re.search(r'class="feed-text[^"]*"[^>]*>(.*?)</a>', seg, re.S)
            if ft:
                preview = strip_tags(ft.group(1))
        dm = DATE_RE.search(html[max(0, cont.start() - 2000):cont.start()])
        date = dm.group(1) if dm else ""
        out.append({"id": pid, "form": form, "title": title, "preview": preview, "date": date})
    return out


def fetch(keyword: str, page: int = 1, label: str = ""):
    from urllib.parse import quote
    q = quote(keyword)
    url = f"https://www.nowcoder.com/search/all?query={q}&type=all&page={page}&t={time.time_ns()}"
    dst = OUT / f"{label or keyword.replace(' ', '_')}.html"
    cmd = ["curl", "-sL", "-A", UA, "-H", "Cache-Control: no-cache",
           "--max-time", "40", "-o", str(dst), "-w", "%{http_code} %{size_download}", url]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        code, size = (r.stdout.strip().split() + ["?", "?"])[:2]
    except subprocess.TimeoutExpired:
        code, size = "TIMEOUT", "0"
    html = dst.read_text(encoding="utf-8", errors="replace") if dst.exists() else ""
    items = parse(html) if len(html) > 50000 else []
    return {"keyword": keyword, "page": page, "http": code, "size": size,
            "html_len": len(html), "items": items,
            "skeleton": len(html) < 50000}


def main():
    keywords = json.loads(sys.argv[1])
    gap = int(sys.argv[2]) if len(sys.argv) > 2 else 25
    results = []
    for i, kw in enumerate(keywords):
        r = fetch(kw)
        results.append(r)
        print(f"[{i+1}/{len(keywords)}] {kw!r} http={r['http']} size={r['size']} "
              f"items={len(r['items'])} skeleton={r['skeleton']}", flush=True)
        for it in r["items"]:
            print(f"    - {it['id']} [{it['form']}] {it['date']} | {it['title'][:60]}", flush=True)
        if i < len(keywords) - 1:
            time.sleep(gap)
    Path("/tmp/ncsearch/results.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
