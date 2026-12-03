#!/usr/bin/env python3
"""content.json을 읽어 기사별 페이지(articles/<id>.html), rss.xml, sitemap.xml을 만든다.
기사를 추가·수정·삭제한 뒤 저장소 최상위에서 `python3 tools/build_pages.py`를 실행한다."""
import json, os, html, datetime, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://www.heritageofkorea.net"
NAME = "Heritage of Korea"


def esc(s):
    return html.escape(str(s or ""), quote=True)


def iso_date(t):
    try:
        return datetime.datetime.strptime(str(t).strip(), "%Y.%m.%d").date()
    except ValueError:
        return None


def page(s):
    url = f"{SITE}/articles/{s['id']}.html"
    img = s.get("image")
    img_abs = (img if img.startswith("http") else f"{SITE}/{img}") if img else ""
    img_src = (img if img.startswith("http") else f"../{img}") if img else ""
    paras = "".join(f"<p>{esc(p)}</p>" for p in s.get("body", []))
    fig = (f'<figure><img src="{esc(img_src)}" alt="{esc(s["title"])}"><figcaption>사진 · {esc(s.get("credit", NAME))}</figcaption></figure>'
           if img else "")
    d = iso_date(s.get("time"))
    return f"""<!doctype html>
<html lang="ko"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(s['title'])} | {NAME}</title>
<meta name="description" content="{esc(s.get('dek', ''))}">
<link rel="canonical" href="{url}">
<link rel="alternate" type="application/rss+xml" title="{NAME}" href="{SITE}/rss.xml">
<meta property="og:type" content="article">
<meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{esc(s['title'])}">
<meta property="og:description" content="{esc(s.get('dek', ''))}">
<meta property="og:url" content="{url}">
{f'<meta property="og:image" content="{esc(img_abs)}">' if img else ''}
{f'<meta property="article:published_time" content="{d.isoformat()}">' if d else ''}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700&family=Noto+Serif+KR:wght@700;900&display=swap">
<style>
:root{{--ink:#1b1410;--muted:#6b5e52;--line:#e6ddd0;--bg:#fbf8f2;--red:#c8322b}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font-family:"Noto Sans KR",sans-serif;line-height:1.85}}
.band{{display:flex;height:8px}}.band i{{flex:1}}.band i:nth-child(1){{background:#1f5fa8}}.band i:nth-child(2){{background:#e0362c}}.band i:nth-child(3){{background:#f3b72e}}.band i:nth-child(4){{background:#fff}}.band i:nth-child(5){{background:#111}}
header{{max-width:760px;margin:0 auto;padding:18px 16px;border-bottom:1px solid var(--line)}}
header a{{font-family:"Noto Serif KR",serif;font-weight:900;font-size:22px;color:var(--ink);text-decoration:none}}
main{{max-width:760px;margin:0 auto;padding:28px 16px 64px}}
.cat{{color:var(--red);font-weight:700;font-size:14px}}
h1{{font-family:"Noto Serif KR",serif;font-size:clamp(26px,5vw,38px);line-height:1.3;margin:8px 0 14px}}
.dek{{color:var(--muted);font-size:17px;margin:0 0 12px}}.meta{{color:var(--muted);font-size:14px;margin-bottom:24px}}
figure{{margin:0 0 24px}}figure img{{width:100%;height:auto;border-radius:6px;display:block}}figcaption{{font-size:13px;color:var(--muted);margin-top:6px}}
article p{{font-size:17px;margin:0 0 18px}}
.back{{display:inline-block;margin-top:24px;padding:10px 18px;border:1px solid var(--ink);color:var(--ink);text-decoration:none;font-weight:700}}
</style>
</head><body>
<div class="band"><i></i><i></i><i></i><i></i><i></i></div>
<header><a href="../index.html">Heritage <span style="color:#b08a4a;font-style:italic">of</span> Korea</a></header>
<main><article>
<div class="cat">{esc(s.get('cat', ''))}</div>
<h1>{esc(s['title'])}</h1>
<p class="dek">{esc(s.get('dek', ''))}</p>
<div class="meta">{esc(s.get('by', NAME))} · {esc(s.get('time', ''))}</div>
{fig}
{paras}
</article>
<a class="back" href="../index.html">Heritage of Korea 첫 화면으로</a>
</main></body></html>
"""


def main():
    data = json.load(open(os.path.join(ROOT, "content.json"), encoding="utf-8"))
    stories = [s for s in data.get("stories", []) if s.get("title")]
    os.makedirs(os.path.join(ROOT, "articles"), exist_ok=True)
    keep = set()
    for s in stories:
        fn = os.path.join(ROOT, "articles", f"{s['id']}.html")
        open(fn, "w", encoding="utf-8").write(page(s))
        keep.add(os.path.abspath(fn))
    for old in glob.glob(os.path.join(ROOT, "articles", "*.html")):
        if os.path.abspath(old) not in keep:
            os.remove(old)

    items = ""
    for s in stories[:50]:
        url = f"{SITE}/articles/{s['id']}.html"
        d = iso_date(s.get("time"))
        pub = (datetime.datetime.combine(d, datetime.time(18, 0)).strftime("%a, %d %b %Y %H:%M:%S +0900") if d else "")
        items += (f"<item><title>{esc(s['title'])}</title><link>{url}</link><guid isPermaLink=\"true\">{url}</guid>"
                  f"<description>{esc(s.get('dek', ''))}</description><category>{esc(s.get('cat', ''))}</category>"
                  + (f"<pubDate>{pub}</pubDate>" if pub else "") + "</item>\n")
    rss = (f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>'
           f"<title>{NAME}</title><link>{SITE}/</link><description>문화유산과 문화예술을 기사와 영상으로 전합니다.</description>"
           f"<language>ko</language>\n{items}</channel></rss>\n")
    open(os.path.join(ROOT, "rss.xml"), "w", encoding="utf-8").write(rss)

    urls = [f"  <url><loc>{SITE}/</loc></url>"]
    for s in stories:
        d = iso_date(s.get("time"))
        urls.append(f"  <url><loc>{SITE}/articles/{s['id']}.html</loc>" + (f"<lastmod>{d.isoformat()}</lastmod>" if d else "") + "</url>")
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>\n"
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write(sm)
    print(f"built {len(stories)} article pages, rss.xml, sitemap.xml")


if __name__ == "__main__":
    main()
