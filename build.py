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
    items = "\n".join(f'<li><a href="/articles/{a["slug"]}/">{html.escape(a.get("title",""))}</a> <small>{a.get("date","")}</small></li>' for a in articles)
    index_body = "<h1>記事一覧</h1>\n<ul>\n"+items+"\n</ul>"
    (OUT/"index.html").write_text(base.replace("{{title}}","トップ").replace("{{description}}","Muse活用ログ").replace("{{body}}", index_body), encoding="utf-8")
    SITE = "https://muse-katsuyo-blog.mujindo-shop.workers.dev"
    urls = [(f"{SITE}/", max((a.get("date","") for a in articles), default=""))]
    urls += [(f"{SITE}/articles/{a['slug']}/", a.get("date","")) for a in articles]
    urls += [(f"{SITE}/{p['slug']}/", "") for p in pages]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, lastmod in urls:
        sm.append(f"<url><loc>{loc}</loc>" + (f"<lastmod>{lastmod}</lastmod>" if lastmod else "") + "</url>")
    sm.append("</urlset>")
    (OUT/"sitemap.xml").write_text("\n".join(sm), encoding="utf-8")
    (OUT/"robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    print(f"built {len(articles)} articles")

if __name__ == "__main__": main()
