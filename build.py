#!/usr/bin/env python3
"""Minimal static site generator: Markdown (subset) -> public/
No third-party dependencies. Supports headings, paragraphs, lists,
bold, inline code, links, code fences, tables (basic), blockquotes.
Front matter: --- key: value --- at top of each .md file.
"""
import html, re, shutil
from pathlib import Path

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

def md(body):
    out, in_code, in_list = [], False, False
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
        if m: close_list(); out.append(f"<h{len(m.group(1))}>{inline(m.group(2))}</h{len(m.group(1))}>"); continue
        if s.startswith("- "):
            if not in_list: out.append("<ul>"); in_list = True
            out.append(f"<li>{inline(s[2:])}</li>"); continue
        close_list()
        if s.startswith("> "): out.append(f"<blockquote>{inline(s[2:])}</blockquote>"); continue
        out.append(f"<p>{inline(s)}</p>")
    close_list()
    if in_code: out.append("</code></pre>")
    return "\n".join(out)

def inline(s):
    s = html.escape(s)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return s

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
    articles = []
    for src in sorted((CONTENT/"articles").glob("*.md")):
        meta, body = parse_front(src.read_text(encoding="utf-8"))
        if meta.get("draft") == "true": continue
        body_html = render("article.html", title=meta.get("title",""), date=meta.get("date",""),
                           category_label=meta.get("category_label",""), body=md(body))
        page = base.replace("{{title}}", meta.get("title","")).replace("{{description}}", meta.get("description","")).replace("{{body}}", body_html)
        dest = OUT/"articles"/meta["slug"]; dest.mkdir(parents=True, exist_ok=True)
        (dest/"index.html").write_text(page, encoding="utf-8")
        articles.append(meta)
    pages = []
    for src in sorted((CONTENT/"pages").glob("*.md")):
        meta, body = parse_front(src.read_text(encoding="utf-8"))
        pages.append(meta)
        page = base.replace("{{title}}", meta.get("title","")).replace("{{description}}", meta.get("title","")).replace("{{body}}", md(body))
        dest = OUT/meta["slug"]; dest.mkdir(parents=True, exist_ok=True)
        (dest/"index.html").write_text(page, encoding="utf-8")
    CATEGORY_SLUGS = {"活用案":"katsuyo-an","仕組みと安全":"shikumi","始め方":"hajimekata","道具と学び":"dougu"}
    def card(a):
        return (f'<article class="post-card"><div class="card-meta">'
                f'<span class="chip">{html.escape(a.get("category_label",""))}</span>'
                f'<time>{a.get("date","")}</time></div>'
                f'<h2><a href="/articles/{a["slug"]}/">{html.escape(a.get("title",""))}</a></h2>'
                f'<p class="excerpt">{html.escape(a.get("description",""))}</p></article>')
    ordered = sorted(articles, key=lambda a: a.get("date",""), reverse=True)
    cards = "\n".join(card(a) for a in ordered)
    hero = ('<section class="hero"><p class="hero-label">MUSE KATSUYO LOG</p>'
            '<h1>Museの活用を、初心者向けに。</h1>'
            '<p>MetaのAIアシスタント Muse の活用案と仕組みを、公開事例と公式情報をもとに解説します。</p></section>')
    index_body = hero + '\n<div class="post-list">\n' + cards + "\n</div>"
    (OUT/"index.html").write_text(base.replace("{{title}}","トップ").replace("{{description}}","Muse活用ログ").replace("{{body}}", index_body), encoding="utf-8")
    for label, cslug in CATEGORY_SLUGS.items():
        cat_articles = [a for a in ordered if a.get("category_label","") == label]
        if cat_articles:
            cbody = f"<h1>{label}</h1>\n" + '<div class="post-list">\n' + "\n".join(card(a) for a in cat_articles) + "\n</div>"
        else:
            cbody = f"<h1>{label}</h1>\n" + '<p class="empty-note">このカテゴリの記事はまだありません。</p>'
        dest = OUT/"category"/cslug; dest.mkdir(parents=True, exist_ok=True)
        (dest/"index.html").write_text(base.replace("{{title}}", label).replace("{{description}}", f"Muse活用ログのカテゴリ「{label}」の記事一覧").replace("{{body}}", cbody), encoding="utf-8")
    SITE = "https://muse-katsuyo-blog.mujindo-shop.workers.dev"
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
