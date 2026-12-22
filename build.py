"""Build the static CV site.

Reads src/i18n/<lang>.json and writes one page per language into public/:
  public/index.html      (English, default)
  public/is/index.html   (Icelandic)
  public/es/index.html   (Spanish)
  public/fr/index.html   (French)
and copies src/assets/ to public/assets/.

Usage:  python build.py
No third-party packages needed.
"""
from __future__ import annotations

import json
import shutil
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
OUT = ROOT / "public"
SITE = "https://soukaina.lausnanet.is/"
LANGS = ["en", "is", "es", "fr"]
LANG_NAMES = {"en": "English", "is": "Íslenska", "es": "Español", "fr": "Français"}
SECTIONS = ["gagnathon", "projects", "about", "experience", "education", "skills", "contact"]
ASSET_VERSION = "5"


def e(s: str) -> str:
    return escape(str(s), quote=True)


def load(lang: str) -> dict:
    return json.loads((SRC / "i18n" / f"{lang}.json").read_text(encoding="utf-8"))


def rel_prefix(t: dict) -> str:
    """Relative path from this page back to the site root."""
    return "../" if t["path"] else ""


def lang_href(t: dict, target: str, pages: dict) -> str:
    return rel_prefix(t) + (pages[target]["path"] or "./")


def heading(idx: int, key: str, title: str) -> str:
    return (
        f'<h2 class="sec-h" id="{key}-h">'
        f'<span class="sec-idx" aria-hidden="true">{idx:02d}</span>'
        f'<span class="sec-sl" aria-hidden="true">//</span>'
        f'<span class="sec-t" data-scramble>{e(title)}</span>'
        f'<span class="sec-rule" aria-hidden="true"></span>'
        f"</h2>"
    )


def ul(points, cls="pts") -> str:
    if not points:
        return ""
    return f'<ul class="{cls}">' + "".join(f"<li>{e(p)}</li>" for p in points) + "</ul>"


def tags(items) -> str:
    return '<ul class="tags" aria-label="Tags">' + "".join(f"<li>{e(x)}</li>" for x in items) + "</ul>"


def project_card(p: dict, n: int) -> str:
    featured = p.get("featured")
    cls = "card proj ar-card reveal" + (" proj--feat" if featured else "")
    head = (
        f'<header class="proj-head">'
        f'<span class="proj-no" aria-hidden="true">case_{n:02d}</span>'
        f'<span class="badge badge--{e(p["badge_kind"])}">{e(p["badge"])}</span>'
        f"</header>"
        f'<h3 class="proj-name">{e(p["name"])}</h3>'
        f'<p class="proj-sub">{e(p["subtitle"])}</p>'
        f'<p class="proj-ctx">{e(p["context"])}</p>'
    )
    body = f'<p class="proj-sum">{e(p["summary"])}</p>' + ul(p.get("points"))
    if p.get("aside"):
        body += f'<p class="proj-aside">{e(p["aside"])}</p>'
    if p.get("link"):
        href, label = p["link"]
        body += f'<p class="proj-link"><a href="{e(href)}" rel="noopener" target="_blank">{e(label)} <span aria-hidden="true">↗</span></a></p>'
    side = ""
    if p.get("readout"):
        rows = "".join(
            f'<div class="ro-row"><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in p["readout"]
        )
        side = (
            f'<figure class="readout"><figcaption>{e(p["readout_title"])}</figcaption>'
            f"<dl>{rows}</dl></figure>"
        )
    if p.get("meters"):
        rows = "".join(
            f'<div class="m-row"><span class="m-k">{e(k)}</span>'
            f'<span class="m-bar" aria-hidden="true"><i style="--v:{int(w)}"></i></span>'
            f'<span class="m-v">{e(v)}</span></div>'
            for k, v, w in p["meters"]
        )
        side = (
            f'<figure class="readout meters"><figcaption>{e(p["meters_title"])}</figcaption>'
            f"{rows}</figure>"
        )
    if featured:
        inner = (
            f'<div class="proj-main">{head}{body}</div>'
            f'<div class="proj-side">{side}{tags(p["tags"])}</div>'
        )
    else:
        inner = head + body + side + tags(p["tags"])
    return f'<article class="{cls}" id="p-{e(p["id"])}" data-tilt>{inner}</article>'


def render(lang: str, pages: dict) -> str:
    t = pages[lang]
    ui, nav, hero = t["ui"], t["nav"], t["hero"]
    pre = rel_prefix(t)
    canonical = SITE + t["path"]
    assets = pre + "assets/"

    alts = "".join(
        f'<link rel="alternate" hreflang="{l}" href="{SITE + pages[l]["path"]}">' for l in LANGS
    ) + f'<link rel="alternate" hreflang="x-default" href="{SITE}">'
    og_alt = "".join(
        f'<meta property="og:locale:alternate" content="{pages[l]["locale"]}">' for l in LANGS if l != lang
    )

    switch = "".join(
        f'<li><a href="{lang_href(t, l, pages)}" hreflang="{l}" lang="{l}" data-lang="{l}"'
        + (' aria-current="true"' if l == lang else "")
        + f' title="{e(LANG_NAMES[l])}">{l.upper()}</a></li>'
        for l in LANGS
    )

    nav_links = "".join(
        f'<li><a href="#{k}" data-nav="{k}"><span class="nl-i" aria-hidden="true">{i + 1:02d}</span>{e(nav[k])}</a></li>'
        for i, k in enumerate(SECTIONS)
    )

    # hero terminal
    status_rows = "".join(
        f'<div class="t-row"><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in hero["status"]
    )
    status_rows += (
        f'<div class="t-row"><dt>{e(hero["status_time_key"])}</dt>'
        f'<dd><time id="clock" data-label="{e(ui["local_time"])}">--:--</time> <span class="t-dim">GMT · {e(ui["local_time"])}</span></dd></div>'
    )
    stats = "".join(
        f'<li class="stat reveal"><span class="stat-v" data-scramble>{e(v)}</span><span class="stat-l">{e(l)}</span></li>'
        for v, l in hero["stats"]
    )

    # gagnathon spotlight + photo placeholder (auto-uses assets/gagnathon-2026.jpg if present)
    g = t["gagnathon"]
    g_facts = "".join(
        f'<div class="ro-row"><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in g["facts"]
    )
    photo_file = SRC / "assets" / "gagnathon-2026.jpg"
    if photo_file.exists():
        g_media = (
            f'<figure class="spot-media spot-media--photo ar-card" data-tilt>'
            f'<img src="{assets}gagnathon-2026.jpg" alt="{e(g["photo_alt"])}" loading="lazy">'
            f'<figcaption class="spot-cap">{e(g["photo_tag"])}</figcaption>'
            f"</figure>"
        )
    else:
        g_media = (
            f'<figure class="spot-media spot-media--empty ar-card" data-tilt>'
            f'<div class="vf" aria-hidden="true">'
            f'<span class="vf-c vf-tl"></span><span class="vf-c vf-tr"></span>'
            f'<span class="vf-c vf-bl"></span><span class="vf-c vf-br"></span>'
            f'<span class="vf-cross"></span>'
            f'<div class="vf-grid"></div>'
            f'<span class="vf-hud vf-hud-t">CAM_01 · REC · 16:10</span>'
            f'<span class="vf-hud vf-hud-b">GAGNAÞON · HAGSTOFA ÍSLANDS</span>'
            f"</div>"
            f'<div class="vf-center">'
            f'<svg class="vf-ic" viewBox="0 0 24 24" width="32" height="32" aria-hidden="true">'
            f'<path d="M4 7h3l2-2h6l2 2h3a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V9a2 2 0 0 1 2-2z"/>'
            f'<circle cx="12" cy="13" r="3.5"/></svg>'
            f'<p class="vf-tag">{e(g["photo_tag"])}</p>'
            f'<p class="vf-title">{e(g["photo_title"])}</p>'
            f'<p class="vf-hint">{e(g["photo_hint"])}</p>'
            f"</div>"
            f"</figure>"
        )

    # projects
    pr = t["projects"]
    cards = "".join(project_card(p, i + 1) for i, p in enumerate(pr["items"]))
    more = "".join(
        '<li class="more-i reveal">'
        + (f'<a href="{e(href)}" rel="noopener" target="_blank" class="more-n">{e(n)} <span aria-hidden="true">↗</span></a>' if href else f'<span class="more-n">{e(n)}</span>')
        + f'<span class="more-d">{e(d)}</span></li>'
        for n, d, href in pr["more"]
    )

    # about
    about = t["about"]
    about_paras = "".join(f"<p>{e(p)}</p>" for p in about["paras"])
    about_card = "".join(f'<div class="t-row"><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in about["card"])

    # experience
    exp_items = "".join(
        f'<li class="tl-i reveal{" tl-i--now" if x.get("current") else ""}">'
        f'<span class="tl-node" aria-hidden="true"></span>'
        f'<p class="tl-date">{e(x["dates"])}</p>'
        f'<h3 class="tl-role">{e(x["role"])}</h3>'
        f'<p class="tl-org">{e(x["org"])} <span class="tl-place">· {e(x["place"])}</span></p>'
        + ul(x["points"])
        + "</li>"
        for x in t["experience"]["items"]
    )

    # education (concise)
    ed = t["education"]

    def edu(x: dict) -> str:
        detail = f'<p class="edu-detail">{e(x["detail"])}</p>' if x.get("detail") else ""
        return (
            f'<article class="card edu ar-card reveal{" edu--now" if x.get("current") else ""}" data-tilt>'
            f'<p class="edu-date">{e(x["dates"])}</p>'
            f'<h3 class="edu-deg">{e(x["degree"])}</h3>'
            f'<p class="edu-school">{e(x["school"])} <span class="tl-place">· {e(x["place"])}</span></p>'
            f"{detail}</article>"
        )

    edu_html = "".join(edu(x) for x in ed["items"])

    # skills + languages
    skills = "".join(
        f'<div class="sk-row reveal"><h3 class="sk-k">{e(k)}</h3>{tags(v)}</div>'
        for k, v in t["skills"]["groups"]
    )
    langs = "".join(
        f'<li class="lg reveal"><span class="lg-n">{e(n)}</span>'
        f'<span class="lg-bar" aria-hidden="true">' + "".join(
            f'<i class="{"on" if j < lvl else ""}"></i>' for j in range(5)
        ) + f'</span><span class="lg-l">{e(lev)}</span></li>'
        for n, lev, lvl in t["languages"]["items"]
    )

    c = t["contact"]
    cv_href = assets + "Soukaina-CV.pdf"

    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(t["meta"]["title"])}</title>
<meta name="description" content="{e(t["meta"]["description"])}">
<meta name="author" content="Soukaina Mahboub Mehboub">
<meta name="color-scheme" content="dark light">
<meta name="theme-color" content="#07090b" media="(prefers-color-scheme: dark)">
<meta name="theme-color" content="#f2f4f1" media="(prefers-color-scheme: light)">
<link rel="canonical" href="{canonical}">
{alts}
<meta property="og:type" content="profile">
<meta property="og:site_name" content="Soukaina Mahboub Mehboub">
<meta property="og:title" content="{e(t["meta"]["og_title"])}">
<meta property="og:description" content="{e(t["meta"]["og_description"])}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE}assets/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Soukaina Mahboub Mehboub, cybersecurity">
<meta property="og:locale" content="{t["locale"]}">
{og_alt}
<meta property="profile:first_name" content="Soukaina">
<meta property="profile:last_name" content="Mahboub Mehboub">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(t["meta"]["og_title"])}">
<meta name="twitter:description" content="{e(t["meta"]["og_description"])}">
<meta name="twitter:image" content="{SITE}assets/og.png">
<link rel="icon" href="{assets}favicon.svg" type="image/svg+xml">
<link rel="icon" href="{assets}favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{assets}apple-touch-icon.png">
<script>
/* theme + language preference, before first paint */
(function(){{
  var d=document.documentElement,s=null;
  try{{s=localStorage.getItem('theme')}}catch(e){{}}
  d.setAttribute('data-theme', s || (matchMedia('(prefers-color-scheme: light)').matches?'light':'dark'));
  d.classList.add('js');
  var here='{lang}',want=null,q=null,paths={json.dumps({l: pages[l]["path"] for l in LANGS})};
  try{{q=new URLSearchParams(location.search).get('lang')}}catch(e){{}}
  if(q&&paths.hasOwnProperty(q)){{want=q;try{{localStorage.setItem('lang',q)}}catch(e){{}}}}
  else if(here==='en'){{
    try{{var ref=document.referrer&&new URL(document.referrer).host===location.host;
      var p=localStorage.getItem('lang');if(p&&p!=='en'&&paths.hasOwnProperty(p)&&!ref)want=p;}}catch(e){{}}
  }}
  if(want&&want!==here){{location.replace('{pre}'+(paths[want]||'./')+location.hash);}}
}})();
</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:ital,wght@0,400;0,500;0,600;1,400&family=Martian+Mono:wght@300;400;500;700&display=swap">
<link rel="stylesheet" href="{assets}site.css?v={ASSET_VERSION}">
<script type="application/ld+json">{json.dumps({
    "@context": "https://schema.org",
    "@type": "Person",
    "name": "Soukaina Mahboub Mehboub",
    "url": SITE,
    "jobTitle": t["hero"]["kicker"],
    "address": {"@type": "PostalAddress", "addressLocality": "Reykjavík", "addressCountry": "IS"},
    "alumniOf": ["Universitat Politècnica de Catalunya", "Aalto University"],
    "affiliation": "University of Iceland",
    "sameAs": ["https://linkedin.com/in/soukainamahboub", "https://github.com/soukainacodes"],
}, ensure_ascii=False)}</script>
</head>
<body>
<a class="skip" href="#main">{e(ui["skip"])}</a>
<div class="bg" aria-hidden="true">
  <canvas class="bg-ar" id="arCanvas"></canvas>
  <div class="bg-grid"></div>
  <div class="bg-scan"></div>
  <div class="bg-glow"></div>
</div>
<div class="ar-hud" aria-hidden="true">
  <span class="ar-c ar-tl"></span><span class="ar-c ar-tr"></span>
  <span class="ar-c ar-bl"></span><span class="ar-c ar-br"></span>
  <span class="ar-tel ar-tel-bl">{e(ui["hud_depth"])} <b id="hudDepth">0.00m</b> · ZOOM <b id="hudZoom">1.00×</b></span>
  <span class="ar-tel ar-tel-br">64.1466°N 21.9426°W</span>
</div>

<header class="bar" id="top">
  <a class="brand" href="#top" aria-label="Soukaina Mahboub Mehboub">
    <span class="brand-p">~/</span>soukaina<span class="brand-c" aria-hidden="true"></span>
  </a>
  <p class="bar-sec" aria-hidden="true"><span class="bar-sec-i" id="secIdx">00</span><span class="bar-sec-n" id="secName">whoami</span><span class="bar-pct" id="secPct">0%</span></p>
  <nav class="bar-nav" id="nav" aria-label="{e(ui["menu"])}">
    <ul>{nav_links}</ul>
  </nav>
  <div class="bar-tools">
    <ul class="langs" aria-label="{e(ui["language"])}">{switch}</ul>
    <button class="theme" id="themeBtn" type="button" aria-label="{e(ui["theme"])}" data-dark="{e(ui["theme_dark"])}" data-light="{e(ui["theme_light"])}">
      <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><circle class="th-sun" cx="12" cy="12" r="4.2"/><path class="th-rays" d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M5.3 18.7l1.6-1.6M17.1 6.9l1.6-1.6"/><path class="th-moon" d="M20 14.6A8 8 0 0 1 9.4 4a8 8 0 1 0 10.6 10.6z"/></svg>
    </button>
    <button class="menu-btn" id="menuBtn" type="button" aria-expanded="false" aria-controls="nav" data-open="{e(ui["menu"])}" data-close="{e(ui["close"])}"><span class="menu-ic" aria-hidden="true"><i></i><i></i></span><span class="vh" id="menuLbl">{e(ui["menu"])}</span></button>
  </div>
  <span class="bar-prog" aria-hidden="true"><i id="progBar"></i></span>
</header>

<main id="main">
<section class="hero" id="hero" aria-labelledby="hero-name">
  <div class="hero-stage" id="heroStage">
    <div class="hero-copy">
      <p class="kicker"><span class="k-dot" aria-hidden="true"></span>{e(hero["kicker"])}</p>
      <h1 class="name" id="hero-name"><span class="name-1">Soukaina</span> <span class="name-2">Mahboub Mehboub</span></h1>
      <p class="pos">{e(hero["positioning"])}</p>
      <p class="tag">{e(hero["tagline"])}</p>
      <div class="ctas">
        <a class="btn btn--pri" href="#gagnathon">{e(hero["cta_projects"])} <span aria-hidden="true">↓</span></a>
        <a class="btn btn--ghost" href="{cv_href}" download="Soukaina-Mahboub-Mehboub-CV.pdf" type="application/pdf"><span aria-hidden="true">↧</span> {e(ui["download_cv"])}</a>
      </div>
    </div>
    <figure class="term ar-card" id="term" data-tilt>
      <figcaption class="term-bar"><span class="term-led" aria-hidden="true"></span><span>tty1 · {e(hero["terminal_title"])}</span><span class="term-sz" aria-hidden="true">AR-HUD</span></figcaption>
      <div class="term-body">
        <p class="t-cmd"><span class="t-ps" aria-hidden="true">$</span> <span class="t-in" data-type>whoami --verbose</span></p>
        <dl class="t-out">{status_rows}</dl>
        <p class="t-cmd t-last"><span class="t-ps" aria-hidden="true">$</span> <span class="t-caret" aria-hidden="true"></span></p>
      </div>
    </figure>
    <ul class="stats">{stats}</ul>
  </div>
  <a class="scroll-cue" href="#gagnathon" aria-hidden="true" tabindex="-1"><span>{e(ui["scroll"])}</span><i></i></a>
</section>

<section class="sec sec--spot" id="gagnathon" aria-labelledby="gagnathon-h" data-sec="01">
  {heading(1, "gagnathon", g["title"])}
  <div class="spot card ar-card reveal" data-zoom>
    <div class="spot-copy">
      <div class="spot-top">
        <span class="badge badge--win">{e(g["badge"])}</span>
        <span class="spot-eye">{e(g["eyebrow"])}</span>
      </div>
      <h3 class="spot-h">{e(g["headline"])}</h3>
      <p class="spot-sum">{e(g["summary"])}</p>
      {ul(g["points"])}
      <figure class="readout spot-log"><figcaption>gagnathon_2026.log</figcaption><dl>{g_facts}</dl></figure>
    </div>
    {g_media}
  </div>
</section>

<section class="sec" id="projects" aria-labelledby="projects-h" data-sec="02">
  {heading(2, "projects", pr["title"])}
  <p class="sec-intro reveal">{e(pr["intro"])}</p>
  <div class="projs">{cards}</div>
  <h3 class="more-h reveal">{e(pr["more_title"])}</h3>
  <ul class="more">{more}</ul>
</section>

<section class="sec" id="about" aria-labelledby="about-h" data-sec="03">
  {heading(3, "about", about["title"])}
  <div class="about">
    <div class="about-text reveal">{about_paras}</div>
    <aside class="card about-card ar-card reveal" data-tilt>
      <p class="card-cap">$ cat {e(about["card_title"])}.txt</p>
      <dl class="t-out">{about_card}</dl>
      <p class="about-note">{e(about["card_note"])}</p>
    </aside>
  </div>
</section>

<section class="sec" id="experience" aria-labelledby="experience-h" data-sec="04">
  {heading(4, "experience", t["experience"]["title"])}
  <div class="tl" id="timeline"><span class="tl-line" aria-hidden="true"><i id="tlFill"></i></span><ol class="tl-list">{exp_items}</ol></div>
</section>

<section class="sec" id="education" aria-labelledby="education-h" data-sec="05">
  {heading(5, "education", ed["title"])}
  <div class="edus">{edu_html}</div>
</section>

<section class="sec" id="skills" aria-labelledby="skills-h" data-sec="06">
  {heading(6, "skills", t["skills"]["title"])}
  <div class="sk">{skills}</div>
  <h3 class="more-h reveal">{e(t["languages"]["title"])}</h3>
  <ul class="lgs">{langs}</ul>
</section>

<section class="sec sec--contact" id="contact" aria-labelledby="contact-h" data-sec="07">
  {heading(7, "contact", c["title"])}
  <div class="contact">
    <div class="contact-copy reveal">
      <p class="contact-lead">{e(c["lead"])}</p>
      <p class="contact-close">{e(c["closing"])}</p>
      <a class="btn btn--pri btn--lg" href="{cv_href}" download="Soukaina-Mahboub-Mehboub-CV.pdf" type="application/pdf"><span aria-hidden="true">↧</span> {e(ui["download_cv"])}</a>
      <p class="cv-note">{e(ui["cv_note"])}</p>
    </div>
    <div class="card contact-card ar-card reveal" data-tilt>
      <p class="card-cap">$ contact --soukaina</p>
      <dl class="c-list">
        <div class="c-row"><dt>{e(c["email"])}</dt><dd><a class="js-mail" href="#contact" data-u="ms.buobham.aniakuos" data-d="moc.liamg">{e(c["noscript_email"])}</a></dd></div>
        <div class="c-row"><dt>{e(c["phone"])}</dt><dd><a href="tel:+3547679796">(+354) 767 9796</a></dd></div>
        <div class="c-row"><dt>{e(c["linkedin"])}</dt><dd><a href="https://linkedin.com/in/soukainamahboub" rel="noopener me" target="_blank">linkedin.com/in/soukainamahboub</a></dd></div>
        <div class="c-row"><dt>{e(c["github"])}</dt><dd><a href="https://github.com/soukainacodes" rel="noopener me" target="_blank">github.com/soukainacodes</a></dd></div>
        <div class="c-row"><dt>{e(c["location"])}</dt><dd>{e(c["location_value"])}</dd></div>
      </dl>
    </div>
  </div>
</section>
</main>

<footer class="foot">
  <p><span class="t-ps" aria-hidden="true">$</span> exit 0</p>
  <p>© 2026 Soukaina Mahboub Mehboub · {e(t["footer"]["line"])} · {e(t["footer"]["updated"])}</p>
  <p><a href="#top">{e(ui["back_top"])} <span aria-hidden="true">↑</span></a></p>
</footer>
<script src="{assets}site.js?v={ASSET_VERSION}" defer></script>
</body>
</html>
"""


def main() -> None:
    pages = {l: load(l) for l in LANGS}
    OUT.mkdir(exist_ok=True)
    for child in OUT.iterdir():
        shutil.rmtree(child) if child.is_dir() else child.unlink()
    shutil.copytree(SRC / "assets", OUT / "assets")
    for l in LANGS:
        target = OUT / pages[l]["path"] / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render(l, pages), encoding="utf-8", newline="\n")
        print("wrote", target.relative_to(ROOT))
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n", encoding="utf-8")
    urls = "".join(
        "<url><loc>" + SITE + pages[l]["path"] + "</loc>"
        + "".join(
            f'<xhtml:link rel="alternate" hreflang="{a}" href="{SITE + pages[a]["path"]}"/>' for a in LANGS
        )
        + "</url>"
        for l in LANGS
    )
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:xhtml="http://www.w3.org/1999/xhtml">' + urls + "</urlset>\n",
        encoding="utf-8",
    )
    (OUT / "404.html").write_text(
        '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        "<title>404 · Soukaina Mahboub Mehboub</title><meta name=\"robots\" content=\"noindex\">"
        "<style>body{margin:0;min-height:100vh;display:grid;place-items:center;background:#07090b;color:#e7ecef;"
        "font:15px/1.6 ui-monospace,Menlo,Consolas,monospace}a{color:#c3f53c}</style>"
        '<p>$ cat page<br>cat: page: No such file or directory<br><br><a href="/">cd ~</a></p></html>\n',
        encoding="utf-8",
    )
    print("done")


if __name__ == "__main__":
    main()
