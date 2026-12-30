#!/usr/bin/env python3
"""Builds the Retirement Plan Karo blog.

Reads content/posts/*.md (front matter between --- lines) and writes the
static site to public/. Run: python3 build.py
"""
import html
import json
import re
import shutil
from datetime import datetime
from pathlib import Path

import markdown
from cover import make_cover
import sys as _sys
_sys.path.insert(0, str(Path(__file__).parent / "scripts"))
from thumbs import render_blog_cover  # noqa: E402

ROOT = Path(__file__).parent
POSTS_DIR = ROOT / "content" / "posts"
OUT = ROOT / "public"
THUMBS = {}
for _tp in sorted((ROOT / "public" / "social").glob("*/thumb.json")):
    try:
        _t = json.loads(_tp.read_text(encoding="utf-8"))
        if _t.get("slug") and _t.get("_theme_used"):
            THUMBS[_t["slug"]] = _t
    except Exception:
        pass
SITE_URL = "https://www.retirementplankaro.com/blog"
OLD_URL = "https://blog.retirementplankaro.com"  # kept only as RSS/LinkedIn guid so Zapier does not repost old items
MAIN_SITE = "https://www.retirementplankaro.com"  # canonical host (www)
SITE_NAME = "Retirement Plan Karo Blog"

# Calculator path -> (category shown on cards, detailed guide on the main site, category hub).
# Links blog posts to the main /articles/ guides so Google sees one connected site.
TOPICS = {
    "/retirement-planner/": ("Retirement", "/articles/how-much-money-to-retire-in-india/", "/articles/retirement/"),
    "/swp-calculator/": ("Retirement", "/articles/annuity-vs-swp-retirement-income/", "/articles/retirement/"),
    "/nps-calculator/": ("Retirement", "/articles/epf-vs-ppf-vs-nps-for-retirement/", "/articles/retirement/"),
    "/epf-calculator/": ("Retirement", "/articles/epf-vs-ppf-vs-nps-for-retirement/", "/articles/retirement/"),
    "/inflation-calculator/": ("Retirement", "/articles/lifestyle-inflation/", "/articles/retirement/"),
    "/ppf-calculator/": ("Safe Savings", "/articles/epf-vs-ppf-vs-nps-for-retirement/", "/articles/safe-savings/"),
    "/sip-calculator/": ("Mutual Funds", "/articles/step-up-sip-explained/", "/articles/mutual-funds/"),
    "/lumpsum-calculator/": ("Mutual Funds", "/articles/lumpsum-vs-sip/", "/articles/mutual-funds/"),
    "/cagr-calculator/": ("Mutual Funds", "/articles/index-funds-vs-active-funds/", "/articles/mutual-funds/"),
    "/income-tax-calculator/": ("Income Tax", "/articles/new-vs-old-tax-regime/", "/articles/income-tax/"),
    "/gratuity-calculator/": ("Income Tax", "/articles/new-vs-old-tax-regime/", "/articles/income-tax/"),
    "/expense-calculator/": ("Budgeting", "/articles/emergency-fund-how-much-and-where/", "/articles/budgeting/"),
}


def _www(u):
    """Use the canonical www host for every link to the main site."""
    return u.replace("https://retirementplankaro.com", "https://www.retirementplankaro.com")


def _topic(p):
    path = re.sub(r"^https?://[^/]+", "", (p.get("tool_url") or "").split("?")[0])
    return TOPICS.get(path)

CSS = """
:root{--brand:#0f5132;--brand2:#198754;--accent:#f59f00;--ink:#1d2433;--muted:#5b6475;--bg:#f7f8fa;--card:#fff;--line:#e6e9ef}
*{box-sizing:border-box}body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Noto Sans","Noto Sans Devanagari",sans-serif;color:var(--ink);background:var(--bg);line-height:1.7;font-size:17px}
a{color:var(--brand2)}header.top{background:var(--brand);color:#fff}header.top .wrap{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:14px 18px}
header.top a{color:#fff;text-decoration:none;font-weight:700}.logo{font-size:20px}.logo span{color:var(--accent)}
.cta-btn{background:var(--accent);color:#1d2433!important;padding:8px 14px;border-radius:8px;font-size:14px;white-space:nowrap}
.wrap{max-width:780px;margin:0 auto;padding:0 18px}main{padding:28px 0 40px}
h1{font-size:30px;line-height:1.3;margin:0 0 10px}h2{font-size:23px;margin-top:34px}h3{font-size:19px}
.meta{color:var(--muted);font-size:14px;margin-bottom:22px}
article{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:26px}
table{border-collapse:collapse;width:100%;margin:16px 0;font-size:15px}th,td{border:1px solid var(--line);padding:9px 10px;text-align:left}th{background:#eef6f1}
blockquote{margin:16px 0;padding:12px 16px;background:#fff8e6;border-left:4px solid var(--accent);border-radius:6px}
.tool-box{margin:28px 0;padding:20px;border-radius:12px;background:linear-gradient(135deg,#0f5132,#198754);color:#fff}
.tool-box a{display:inline-block;margin-top:10px;background:var(--accent);color:#1d2433;padding:10px 18px;border-radius:8px;font-weight:700;text-decoration:none}
.post-list{list-style:none;padding:0;margin:0}.post-list li{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:18px 20px;margin-bottom:14px}
.post-list a.t{font-size:20px;font-weight:700;text-decoration:none;color:var(--ink)}.post-list p{margin:6px 0 0;color:var(--muted)}
.disclaimer{font-size:13px;color:var(--muted);margin-top:28px;border-top:1px solid var(--line);padding-top:12px}
.crumbs{font-size:14px;color:var(--muted);margin:0 0 12px}.crumbs a{color:var(--muted)}
.post-list .when{font-size:13px;color:var(--muted);margin:0 0 4px}
.guides{margin:30px 0 0}.guides a{display:inline-block;margin:4px 8px 4px 0}
footer{text-align:center;color:var(--muted);font-size:14px;padding:24px 0 40px}
footer .social{margin-top:8px;line-height:1.9}
@media(max-width:600px){h1{font-size:25px}article{padding:18px}body{font-size:16px}}
"""

DISCLAIMER = ("This article is for education only and is not investment advice. "
              "Returns shown are assumptions, not guarantees. Please consult a "
              "SEBI-registered adviser before making investment decisions.")


def parse(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        raise ValueError(f"{path.name}: missing front matter")
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"')
    for key in ("title", "description", "date", "slug"):
        if not meta.get(key):
            raise ValueError(f"{path.name}: front matter needs '{key}'")
    meta["body_md"] = m.group(2)
    meta["dt"] = datetime.strptime(meta["date"], "%Y-%m-%d")
    return meta


def page(title, description, canonical, body, extra_head=""):
    return _blogify(_page(title, description, canonical, body, extra_head))


def _blogify(h):
    import re as _re
    return _re.sub(r'(href|src)="/(?!blog/|/)', r'\1="/blog/', h)


def _page(title, description, canonical, body, extra_head=""):
    t, d = html.escape(title), html.escape(description)
    return f"""<!DOCTYPE html>
<html lang="{'hi' if re.search('[ऀ-ॿ]', title) else 'en-IN'}">
<head>
<script>(function(l){{if(l.hostname==='blog.retirementplankaro.com'||/\\.pages\\.dev$/.test(l.hostname)){{var p=l.pathname.indexOf('/blog/')===0?l.pathname:'/blog'+l.pathname;l.replace('https://www.retirementplankaro.com'+p+l.search+l.hash);}}}})(location);</script>
<!-- Google Tag Manager -->
<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':
new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],
j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=
'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);
}})(window,document,'script','dataLayer','GTM-P2T92LMS');</script>
<!-- End Google Tag Manager -->
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t}</title>
<meta name="description" content="{d}">
<link rel="canonical" href="{canonical}">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{canonical}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="{SITE_NAME}">
<meta name="twitter:card" content="summary_large_image">
<link rel="alternate" type="application/rss+xml" title="{SITE_NAME}" href="{SITE_URL}/rss.xml">
<style>{CSS}</style>
{extra_head}
</head>
<body>
<!-- Google Tag Manager (noscript) -->
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=GTM-P2T92LMS"
height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
<!-- End Google Tag Manager (noscript) -->
<header class="top"><div class="wrap">
<a class="logo" href="/">Retirement Plan <span>Karo</span></a>
<a class="cta-btn" href="{MAIN_SITE}/retirement-planner/?utm_source=blog&amp;utm_medium=header&amp;utm_campaign=blog-header">Free Retirement Plan &rarr;</a>
</div></header>
<main><div class="wrap">
{body}
</div></main>
<footer>&copy; {datetime.now().year} <a href="{MAIN_SITE}/?utm_source=blog&amp;utm_medium=footer&amp;utm_campaign=blog-footer">retirementplankaro.com</a> &middot; <a href="/">Blog</a> &middot; <a href="/rss.xml">RSS</a><div class="social">Follow: <a href="https://www.instagram.com/retirementplankaro/" target="_blank" rel="noopener">Instagram</a> &middot; <a href="https://www.facebook.com/profile.php?id=61596801606729" target="_blank" rel="noopener">Facebook</a> &middot; <a href="https://www.youtube.com/@RetirementPlanKaro" target="_blank" rel="noopener">YouTube</a> &middot; <a href="https://www.linkedin.com/company/retirementplankaro" target="_blank" rel="noopener">LinkedIn</a> &middot; <a href="https://t.me/RetirementPlankaro_001" target="_blank" rel="noopener">Telegram</a> &middot; <a href="https://www.threads.com/@retirementplankaro" target="_blank" rel="noopener">Threads</a> &middot; <a href="https://chat.whatsapp.com/LlG1Zjwe8ih4BAq2xktQZ3" target="_blank" rel="noopener">WhatsApp</a></div></footer>
</body>
</html>
"""



def _linkedin_text(p):
    """Native LinkedIn text: hook + first paragraphs of the article, no links, no hashtags."""
    paras = []
    for block in re.split(r"\n\s*\n", p.get("body_md", "")):
        b = block.strip()
        if not b or b.startswith(("#", "|", "- ", "* ", ">", "<")):
            if paras and b.startswith("#"):
                break
            continue
        b = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", b)
        b = re.sub(r"[*_`]", "", b)
        b = " ".join(x for x in re.split(r"(?<=[.?!])\s+", b) if "Python" not in x)
        paras.append(b)
        if sum(len(x) for x in paras) > 900:
            break
    body = "\n\n".join(paras)[:1300]
    return (f"{p['title']}\n\n{body}\n\n"
            f"Poora hisaab, table aur free {p.get('tool_name', 'calculator').replace('Free ', '')}: "
            f"Google par search karein \"Retirement Plan Karo blog\".\n\n"
            f"Aap kya karte? Comment mein batao.\n\n"
            f"Educational only, not investment advice.")

def build():
    keep = OUT / "social"
    tmp_social = OUT.parent / ".social_keep"
    if keep.exists():
        if tmp_social.exists():
            shutil.rmtree(tmp_social)
        shutil.move(str(keep), str(tmp_social))
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    if tmp_social.exists():
        shutil.move(str(tmp_social), str(keep))
    posts = sorted((parse(p) for p in POSTS_DIR.glob("*.md")),
                   key=lambda p: p["date"], reverse=True)
    slugs = [p["slug"] for p in posts]
    if len(slugs) != len(set(slugs)):
        raise ValueError("duplicate slug in content/posts")
    # Merged or moved posts (data/redirects.json: {"old-slug": "kept-slug" or full main-site URL}): the old URL gets a
    # page that sends readers and Google to the kept post (instant meta refresh + canonical,
    # which Google treats as a permanent redirect; works behind the /blog/ proxy).
    redirects_file = ROOT / "data" / "redirects.json"
    redirects = json.loads(redirects_file.read_text(encoding="utf-8")) if redirects_file.exists() else {}
    redirects = {k: v for k, v in redirects.items() if not k.startswith("_")}
    by_slug = {p["slug"]: p for p in posts}
    for old, new in redirects.items():
        if old in by_slug:
            raise ValueError(f"{old} is both a live post and a redirect in data/redirects.json")
        if new.startswith("https://"):
            target, title = new, "Retirement Plan Karo"
        elif new in by_slug:
            target, title = f"{SITE_URL}/{new}/", html.escape(by_slug[new]["title"])
        else:
            raise ValueError(f"redirect target {new} is not a post or a full https URL")
        d = OUT / old
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(
            '<!DOCTYPE html>\n<html lang="en-IN"><head><meta charset="utf-8">'
            f'<title>{title}</title><link rel="canonical" href="{target}">'
            f'<meta http-equiv="refresh" content="0; url={target}">'
            f'<script>location.replace("{target}"+location.search+location.hash)</script>'
            '<meta name="viewport" content="width=device-width,initial-scale=1"></head>'
            f'<body><p>Ye article ab yahan hai: <a href="{target}">{title}</a></p></body></html>\n',
            encoding="utf-8")

    md = markdown.Markdown(extensions=["tables", "toc", "sane_lists"])
    for p in posts:
        md.reset()
        body_html = _www(md.convert(p["body_md"]))
        if p.get("tool_url"):
            p["tool_url"] = _www(p["tool_url"])
        url = f"{SITE_URL}/{p['slug']}/"
        tool = ""
        if p.get("tool_url"):
            if "utm_source=" not in p["tool_url"]:
                sep = "&" if "?" in p["tool_url"] else "?"
                p["tool_url"] += f"{sep}utm_source=blog&utm_medium=article&utm_campaign={p['slug']}"
            tool = (f'<div class="tool-box"><strong>{html.escape(p.get("tool_name", "Free Calculator"))}</strong>'
                    f'<div>Apna exact number 30 second mein nikaalein, bilkul free.</div>'
                    f'<a href="{html.escape(p["tool_url"])}">Try it free &rarr;</a></div>')
        schema = {
            "@context": "https://schema.org", "@type": "BlogPosting",
            "headline": p["title"], "description": p["description"],
            "datePublished": p["date"], "dateModified": p.get("updated") or p["date"],
            "inLanguage": "en-IN",
            "mainEntityOfPage": url,
            "isPartOf": {"@type": "Blog", "name": SITE_NAME, "url": f"{SITE_URL}/"},
            "author": {"@type": "Organization", "name": "Retirement Plan Karo", "url": MAIN_SITE},
            "publisher": {"@type": "Organization", "name": "Retirement Plan Karo", "url": MAIN_SITE},
        }
        tspec = THUMBS.get(p["slug"])
        if tspec:  # thumbnails v4: same design as the Reel/carousel cover (scripts/thumbs.py)
            render_blog_cover(tspec, OUT / p["slug"] / "cover.jpg")
        else:
            make_cover(p["title"], p.get("tool_name", ""), OUT / p["slug"] / "cover.jpg")
        cover_url = f"{SITE_URL}/{p['slug']}/cover.jpg"
        schema["image"] = cover_url
        head = (f'<meta property="og:type" content="article"><meta property="og:title" content="{html.escape(p["title"])}">'
                f'<meta property="og:description" content="{html.escape(p["description"])}">'
                f'<meta property="og:url" content="{url}"><meta property="og:image" content="{cover_url}">'
                f'<meta name="twitter:card" content="summary_large_image">\n'
                f'<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>')
        faq = re.findall(r"^### ([^\n]+\?)[ \t]*\n+(.+?)(?=\n### |\n## |\Z)", p["body_md"], re.M | re.S)
        if faq:
            faq_schema = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q.strip(),
                 "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"\s+", " ", a).strip()}}
                for q, a in faq]}
            head += f'\n<script type="application/ld+json">{json.dumps(faq_schema, ensure_ascii=False)}</script>'
        crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{MAIN_SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "Blog", "item": f"{SITE_URL}/"},
            {"@type": "ListItem", "position": 3, "name": p["title"], "item": url}]}
        head += f'\n<script type="application/ld+json">{json.dumps(crumbs, ensure_ascii=False)}</script>'
        # Internal links: same calculator first, then shared words in slug, then newest.
        words = set(p["slug"].split("-")) - {"kitna", "kitni", "ke", "ki", "se", "mein", "liye", "hona", "chahiye"}
        others = [o for o in posts if o["slug"] != p["slug"]]
        others.sort(key=lambda o: (o.get("tool_url", "").split("?")[0] == p.get("tool_url", "").split("?")[0],
                                   len(words & set(o["slug"].split("-"))), o["date"]), reverse=True)
        related = "".join(f'<li><a href="/{o["slug"]}/">{html.escape(o["title"])}</a></li>' for o in others[:4])
        related = f'<section class="related"><h2>Ye bhi padhein</h2><ul>{related}</ul></section>' if related else ""
        topic = _topic(p)
        guide = ""
        if topic:
            guide = (f'<section class="guide"><h2>Detailed guide padhein</h2><ul>'
                     f'<li><a href="{MAIN_SITE}{topic[1]}">Is topic par poori English guide</a></li>'
                     f'<li><a href="{MAIN_SITE}{topic[2]}">Saari {html.escape(topic[0])} guides</a></li>'
                     f'<li><a href="{MAIN_SITE}/articles/">Retirement Plan Karo ke sabhi articles</a></li></ul></section>')
        crumb = (f'<nav class="crumbs" aria-label="Breadcrumb"><a href="{MAIN_SITE}/">Home</a> &rsaquo; '
                 f'<a href="/">Blog</a> &rsaquo; <span>{html.escape(p["title"])}</span></nav>')
        dates = f'<time datetime="{p["date"]}">{p["dt"].strftime("%d %B %Y")}</time>'
        if p.get("updated") and p["updated"] != p["date"]:
            dates += f' &middot; Updated <time datetime="{p["updated"]}">{p["updated"]}</time>'
        cat = f' &middot; {html.escape(topic[0])}' if topic else ""
        body = (f'{crumb}<article><h1>{html.escape(p["title"])}</h1>'
                f'<div class="meta">{dates} &middot; Retirement Plan Karo{cat}</div>'
                f'{body_html}{tool}{guide}{related}<p class="disclaimer">{DISCLAIMER}</p></article>')
        d = OUT / p["slug"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(page(p["title"], p["description"], url, body, head), encoding="utf-8")

    def _card(p):
        t = _topic(p)
        cat = f' &middot; {html.escape(t[0])}' if t else ""
        return (f'<li><p class="when"><time datetime="{p["date"]}">{p["dt"].strftime("%d %B %Y")}</time>{cat}</p>'
                f'<a class="t" href="/{p["slug"]}/">{html.escape(p["title"])}</a>'
                f'<p>{html.escape(p["description"])}</p></li>')
    items = "".join(_card(p) for p in posts)
    hubs = [("Retirement", "retirement"), ("Mutual Funds", "mutual-funds"), ("Income Tax", "income-tax"),
            ("Safe Savings", "safe-savings"), ("Budgeting", "budgeting"), ("Insurance", "insurance"),
            ("Loans and Credit", "loans-and-credit"), ("Goals and Family", "goals-and-family")]
    guides = "".join(f'<a href="{MAIN_SITE}/articles/{s}/">{n}</a>' for n, s in hubs)
    index_body = ('<nav class="crumbs" aria-label="Breadcrumb"><a href="' + MAIN_SITE + '/">Home</a> &rsaquo; <span>Blog</span></nav>'
                  '<h1>Retirement Plan Karo Blog</h1>'
                  '<p class="meta">Retirement, SIP, tax, EPF, NPS, PPF: simple language mein, roz naya article.</p>'
                  f'<ul class="post-list">{items}</ul>'
                  f'<section class="guides"><h2>Detailed guides (English)</h2><p>{guides}</p></section>')
    blog_schema = {"@context": "https://schema.org", "@type": "Blog", "name": SITE_NAME,
                   "url": f"{SITE_URL}/", "inLanguage": "en-IN",
                   "publisher": {"@type": "Organization", "name": "Retirement Plan Karo", "url": MAIN_SITE},
                   "blogPost": [{"@type": "BlogPosting", "headline": p["title"],
                                 "url": f"{SITE_URL}/{p['slug']}/", "datePublished": p["date"]} for p in posts[:30]]}
    index_head = f'<script type="application/ld+json">{json.dumps(blog_schema, ensure_ascii=False)}</script>'
    (OUT / "index.html").write_text(page(
        "Retirement Plan Karo Blog: Retirement, SIP, Tax and Pension Guides",
        "Simple guides on retirement planning, SIP, income tax, EPF, NPS and PPF for Indian families.",
        SITE_URL + "/", index_body, index_head), encoding="utf-8")

    newest = posts[0]["date"] if posts else datetime.now().strftime("%Y-%m-%d")
    urls = [f"<url><loc>{SITE_URL}/</loc><lastmod>{newest}</lastmod></url>"] + [
        f"<url><loc>{SITE_URL}/{p['slug']}/</loc><lastmod>{p.get('updated') or p['date']}</lastmod></url>" for p in posts]
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join(urls) + "</urlset>\n", encoding="utf-8")
    rss_items = "".join(
        f"<item><title>{html.escape(p['title'])}</title><link>{SITE_URL}/{p['slug']}/</link>"
        f"<guid>{OLD_URL}/{p['slug']}/</guid><pubDate>{p['dt'].strftime('%a, %d %b %Y 06:00:00 +0530')}</pubDate>"
        f"<description>{html.escape(p['description'])}</description></item>" for p in posts[:30])
    (OUT / "rss.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>{SITE_NAME}</title>'
        f"<link>{SITE_URL}/</link><description>Retirement and money guides for India</description>{rss_items}</channel></rss>\n",
        encoding="utf-8")
    # LinkedIn feed: every article with its cover image (enclosure), links carry LinkedIn UTM tags.
    # Read by the free Zapier "RSS -> LinkedIn company update" automation (posts as an image post).
    li_items = []
    # LinkedIn (2026): posts with external links lose ~20-60% reach and twice-a-day posting
    # cuts reach per post. So: ONE post per day, native long text, NO link in the text.
    seen_days = set()
    li_posts = []
    for p in posts:
        # News, deep and other extra posts set "linkedin: skip" so the day's main SEO post stays the one LinkedIn post.
        if str(p.get("linkedin", "")).strip().lower() in ("skip", "no", "false"):
            continue
        if p["date"] in seen_days:
            continue
        seen_days.add(p["date"])
        li_posts.append(p)
    for p in li_posts[:15]:
        utm = f"utm_source=linkedin&utm_medium=social&utm_campaign={p['slug']}"
        link = f"{SITE_URL}/{p['slug']}/?{utm}"
        text = (p.get("linkedin_text") or "").replace("\\n", "\n") or _linkedin_text(p)
        li_items.append(
            f"<item><title>{html.escape(p['title'])}</title><link>{html.escape(link)}</link>"
            f"<guid isPermaLink=\"false\">{OLD_URL}/{p['slug']}/</guid>"
            f"<pubDate>{p['dt'].strftime('%a, %d %b %Y 06:00:00 +0530')}</pubDate>"
            f"<description>{html.escape(text)}</description>"
            f'<enclosure url="{SITE_URL}/{p["slug"]}/cover.jpg" type="image/jpeg" length="0"/></item>')
    (OUT / "linkedin.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>{SITE_NAME} LinkedIn</title>'
        f"<link>{SITE_URL}/</link><description>New articles for LinkedIn</description>{''.join(li_items)}</channel></rss>\n",
        encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n", encoding="utf-8")
    print(f"Built {len(posts)} post(s) into {OUT}")


if __name__ == "__main__":
    build()
