#!/usr/bin/env python3
"""Minimal static site generator: Markdown (subset) -> public/
No third-party dependencies. Supports headings, paragraphs, lists,
bold, inline code, links, code fences, tables (basic), blockquotes.
Front matter: --- key: value --- at top of each .md file.
"""
import html, math, re, shutil
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
from pathlib import Path
from urllib.parse import quote

JST = timezone(timedelta(hours=9))

ROOT = Path(__file__).parent
CONTENT, TEMPLATES, STATIC, OUT = ROOT/"content", ROOT/"templates", ROOT/"static", ROOT/"public"

def parse_front(text):
    meta, body = {}, text
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            for line in text[3:end].strip().splitlines():
                if ":" in line:
                    k, v = line.split(":", 1); meta[k.strip()] = v.strip()
            body = text[end+4:].lstrip("\n")
    return meta, body

def heading_plain(text):
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return text.replace("**", "").replace("`", "").strip()

def heading_id(text, seen):
    base = re.sub(r"[^\w-]+", "-", heading_plain(text)).strip("-") or "section"
    slug, i = base, 2
    while slug in seen:
        slug = f"{base}-{i}"; i += 1
    seen.add(slug)
    return slug

def md(body):
    out, in_code, in_list = [], False, False
    headings, seen_ids = [], set()
    def close_list():
        nonlocal in_list
        if in_list: out.append("</ul>"); in_list = False
    for line in body.splitlines():
        if line.startswith("```"):
            close_list()
            out.append("</code></pre>" if in_code else "<pre><code>"); in_code = not in_code; continue
        if in_code: out.append(html.escape(line)); continue
        s = line.strip()
        if not s: close_list(); continue
        m = re.match(r"(#{1,3})\s+(.*)", s)
        if m:
            close_list()
            level = len(m.group(1))
            if level >= 2:
                hid = heading_id(m.group(2), seen_ids)
                headings.append((level, heading_plain(m.group(2)), hid))
                out.append(f"<h{level} id=\"{hid}\">{inline(m.group(2))}</h{level}>")
            else:
                out.append(f"<h{level}>{inline(m.group(2))}</h{level}>")
            continue
        if s.startswith("- "):
            if not in_list: out.append("<ul>"); in_list = True
            out.append(f"<li>{inline(s[2:])}</li>"); continue
        close_list()
        if s.startswith("> "): out.append(f"<blockquote>{inline(s[2:])}</blockquote>"); continue
        out.append(f"<p>{inline(s)}</p>")
    close_list()
    if in_code: out.append("</code></pre>")
    return "\n".join(out), headings

def toc_html(headings):
    if not headings: return ""
    items = []
    for level, text, hid in headings:
        cls = "toc-h3" if level == 3 else "toc-h2"
        items.append(f'<li class="{cls}"><a href="#{hid}">{html.escape(text)}</a></li>')
    return ('<nav class="toc" aria-label="目次"><p class="toc-title">目次</p><ul>'
            + "\n".join(items) + "</ul></nav>")

def related_html(current, articles):
    others = [a for a in articles if a.get("slug") != current.get("slug")]
    same = [a for a in others if a.get("category_label") == current.get("category_label")]
    rest = [a for a in others if a.get("category_label") != current.get("category_label")]
    picked = (sorted(same, key=lambda a: a.get("date", ""), reverse=True)
              + sorted(rest, key=lambda a: a.get("date", ""), reverse=True))[:3]
    if not picked: return ""
    items = "".join(
        f'<li><a href="/articles/{a["slug"]}/"><span class="chip">{html.escape(a.get("category_label", ""))}</span>'
        f'<span class="related-title">{html.escape(a.get("title", ""))}</span>'
        f'<time>{a.get("date", "")}</time></a></li>' for a in picked)
    return ('<section class="related"><h2>関連記事</h2><ul>' + items + "</ul></section>")

def inline(s):
    s = html.escape(s)
    s = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)",
               r'<img src="\2" alt="\1" loading="lazy" style="max-width:100%;height:auto;border-radius:12px;display:block;margin:1em auto">', s)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return s

def reading_minutes(body):
    text = []
    for line in body.splitlines():
        line = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", line)
        line = re.sub(r"^#{1,3}\s+|^[-*]\s+|^>\s+", "", line)
        line = line.replace("**", "").replace("`", "").strip()
        text.append(line)
    chars = sum(len(re.sub(r"\s+", "", t)) for t in text)
    return max(1, math.ceil(chars / 500))

def render(template, **kw):
    t = (TEMPLATES/template).read_text(encoding="utf-8")
    for k, v in kw.items(): t = t.replace("{{"+k+"}}", v)
    return t

def main():
    if OUT.exists(): shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for f in sorted(STATIC.iterdir()):
        if f.is_file(): shutil.copy(f, OUT/f.name)
    base = (TEMPLATES/"base.html").read_text(encoding="utf-8")
    SITE = "https://muse-katsuyo-blog.mujindo-shop.workers.dev"
    OG_DEFAULT = SITE + "/ogp.png"
    CATEGORY_SLUGS = {"活用案":"katsuyo-an","仕組みと安全":"shikumi","始め方":"hajimekata","道具と学び":"dougu"}
    articles = []
    pending = []
    for src in sorted((CONTENT/"articles").glob("*.md")):
        meta, body = parse_front(src.read_text(encoding="utf-8"))
        if meta.get("draft") == "true": continue
        body_html, headings = md(body)
        pending.append((meta, body, body_html, headings))
        articles.append(meta)
    for meta, body_md, body_html, headings in pending:
        url = f"{SITE}/articles/{meta['slug']}/"
        share_url = ("https://x.com/intent/post?text=" + quote(meta.get("title", ""))
                     + "&amp;url=" + quote(url))
        body_html = render("article.html", title=meta.get("title",""), date=meta.get("date",""),
                           category_label=meta.get("category_label",""),
                           category_slug=CATEGORY_SLUGS.get(meta.get("category_label",""), ""),
                           reading_time=f"約{reading_minutes(body_md)}分",
                           toc=toc_html(headings), related=related_html(meta, articles),
                           share_url=share_url, body=body_html)
        page = base.replace("{{title}}", meta.get("title","")).replace("{{description}}", meta.get("description","")).replace("{{og_image}}", meta.get("og_image") or (SITE + "/ogp-" + meta["slug"] + ".png")).replace("{{body}}", body_html)
        dest = OUT/"articles"/meta["slug"]; dest.mkdir(parents=True, exist_ok=True)
        (dest/"index.html").write_text(page, encoding="utf-8")
    pages = []
    for src in sorted((CONTENT/"pages").glob("*.md")):
        meta, body = parse_front(src.read_text(encoding="utf-8"))
        pages.append(meta)
        page_body, _ = md(body)
        page = base.replace("{{title}}", meta.get("title","")).replace("{{description}}", meta.get("title","")).replace("{{og_image}}", OG_DEFAULT).replace("{{body}}", page_body)
        dest = OUT/meta["slug"]; dest.mkdir(parents=True, exist_ok=True)
        (dest/"index.html").write_text(page, encoding="utf-8")
    def card(a):
        return (f'<article class="post-card"><div class="card-meta">'
                f'<span class="chip">{html.escape(a.get("category_label",""))}</span>'
                f'<time>{a.get("date","")}</time></div>'
                f'<h2><a href="/articles/{a["slug"]}/">{html.escape(a.get("title",""))}</a></h2>'
                f'<p class="excerpt">{html.escape(a.get("description",""))}</p></article>')
    ordered = sorted(articles, key=lambda a: a.get("date",""), reverse=True)
    cards = "\n".join(card(a) for a in ordered)
    hero = ('<section class="hero"><p class="hero-label">MUSE KATSUYO LOG</p>'
            '<h1>発信した活用案とニュースを、記録に残す。</h1>'
            '<p>AIアシスタント Muse の活用を発信する『Muse活用ログ』の記録ブログです。XとYouTubeで発信した活用案やニュースを、週ごとにまとめて残しています。活用案の解説記事も、こちらで読み返せます。</p></section>')
    starter_order = {"permissions-by-action": 0, "progress-table-from-email": 1, "morning-schedule-auto": 2}
    starters = sorted([a for a in ordered if a.get("slug") in starter_order],
                      key=lambda a: starter_order[a["slug"]])
    start_body = ('<section class="start-here"><h2>はじめての方はこちら</h2>'
            '<p>Museに何を任せられるか、まずこの3本から。最初に読むなら、任せる前の権限設定の記事がおすすめです。</p>'
            '<div class="post-list">\n' + "\n".join(card(a) for a in starters) + "\n</div></section>")
    index_body = hero + "\n" + start_body + '\n<h2 class="list-heading">すべての記事</h2>\n<div class="post-list">\n' + cards + "\n</div>"
    (OUT/"index.html").write_text(base.replace("{{title}}","トップ").replace("{{description}}","AIアシスタント Muse の活用を発信する『Muse活用ログ』の記録ブログ。XとYouTubeで発信した活用案やニュースを、週ごとにまとめて残しています。活用案の解説記事も、こちらで読み返せます").replace("{{og_image}}", OG_DEFAULT).replace("{{body}}", index_body), encoding="utf-8")
    items = []
    for a in ordered:
        link = f"{SITE}/articles/{a['slug']}/"
        pub = format_datetime(datetime.strptime(a.get("date", ""), "%Y-%m-%d").replace(tzinfo=JST))
        items.append("<item><title>" + html.escape(a.get("title", "")) + "</title>"
            "<link>" + link + "</link><guid>" + link + "</guid>"
            "<description>" + html.escape(a.get("description", "")) + "</description>"
            "<pubDate>" + pub + "</pubDate></item>")
    feed = ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0">\n<channel>\n'
            "<title>Muse活用ログ</title><link>" + SITE + "/</link>"
            "<description>AIアシスタント Muse の活用を発信する『Muse活用ログ』の記録ブログ。XとYouTubeで発信した活用案やニュースを、週ごとにまとめて残しています。活用案の解説記事も、こちらで読み返せます</description>"
            "<language>ja</language>\n" + "\n".join(items) + "\n</channel>\n</rss>")
    (OUT/"feed.xml").write_text(feed, encoding="utf-8")
    for label, cslug in CATEGORY_SLUGS.items():
        cat_articles = [a for a in ordered if a.get("category_label","") == label]
        if cat_articles:
            cbody = f"<h1>{label}</h1>\n" + '<div class="post-list">\n' + "\n".join(card(a) for a in cat_articles) + "\n</div>"
        else:
            cbody = f"<h1>{label}</h1>\n" + '<p class="empty-note">このカテゴリの記事はまだありません。</p>'
        dest = OUT/"category"/cslug; dest.mkdir(parents=True, exist_ok=True)
        (dest/"index.html").write_text(base.replace("{{title}}", label).replace("{{description}}", f"Muse活用ログのカテゴリ「{label}」の記事一覧").replace("{{og_image}}", OG_DEFAULT).replace("{{body}}", cbody), encoding="utf-8")
    urls = [(f"{SITE}/", max((a.get("date","") for a in articles), default=""))]
    urls += [(f"{SITE}/articles/{a['slug']}/", a.get("date","")) for a in articles]
    urls += [(f"{SITE}/category/{s}/", "") for s in CATEGORY_SLUGS.values()]
    urls += [(f"{SITE}/{p['slug']}/", "") for p in pages]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, lastmod in urls:
        sm.append(f"<url><loc>{loc}</loc>" + (f"<lastmod>{lastmod}</lastmod>" if lastmod else "") + "</url>")
    sm.append("</urlset>")
    (OUT/"sitemap.xml").write_text("\n".join(sm), encoding="utf-8")
    (OUT/"robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    print(f"built {len(articles)} articles")

if __name__ == "__main__": main()
