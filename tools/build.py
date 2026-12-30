#!/usr/bin/env python3
"""Render the portfolio from tools/content.py into static HTML.

    python tools/build.py

Writes index.html, one page per area (ai-infra, ai-product, backend), about/index.html and work/<slug>/index.html. Every page shares
one head, nav and footer, so the system stays consistent.
"""

from __future__ import annotations

import html
import importlib.util
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"
sys.path.insert(0, str(TOOLS))


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, TOOLS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


C = load("content")
C.CASES += [load(name).CASE for name in ("llmd", "unwrite", "ui_sentinel")]

from components import transcripts  # noqa: E402  (tools/ is on sys.path)
from diagrams import DIAGRAMS  # noqa: E402
from flowdefs import FLOWS  # noqa: E402
from charts import CHARTS  # noqa: E402
from figures import ART, FIGURES  # noqa: E402
from home_data import KV, PROJECTS, RUST, SERVICE, SMALLER, TRACKS  # noqa: E402

esc = html.escape


# --------------------------------------------------------------------------
# shell
# --------------------------------------------------------------------------

def page(title: str, desc: str, body: str, current: str, path: str, color: str = "blue", foot: bool = True) -> str:
    def nav_link(href: str, label: str, key: str) -> str:
        cur = ' aria-current="page"' if key == current else ""
        return f'<li><a href="{href}"{cur}>{label}</a></li>'

    # The home page ends with the contact section, so it has no second row of the same links.
    footer = f"""
  <footer class="foot wrap">
    <ul><li><a href="mailto:{C.EMAIL}">{C.EMAIL}</a></li><li><a href="{C.LINKEDIN}">LinkedIn</a></li><li><a href="{C.GITHUB}">GitHub</a></li></ul>
  </footer>""" if foot else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(desc)}">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(desc)}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="https://homiel.github.io{path}">
  <meta property="og:image" content="https://homiel.github.io/img/og.png">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="theme-color" content="#FFFFFF" media="(prefers-color-scheme: light)">
  <meta name="theme-color" content="#121216" media="(prefers-color-scheme: dark)">
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="preload" href="/fonts/gabarito.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/fonts/google-sans-flex.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="/styles.css">
  <script>(function(){{var t=localStorage.getItem("theme");if(t==="light"||t==="dark")document.documentElement.dataset.theme=t;}})();</script>
</head>
<body class="c-{color}">
  <a class="skip" href="#main">Skip to content</a>
  <header class="top{" top--home" if current == "home" else ""}"><div class="nav wrap">
    <a class="nav__name" href="/">Adalyn Lou</a>
    <nav aria-label="Primary">
      <ul class="nav__areas">{"".join(nav_link(f"/{slug}/", name, slug) for slug, _, name, *_ in TRACKS)}</ul>
      <ul>
        {nav_link("/about/", "About", "about")}
        <li><a href="/#contact">Contact</a></li>
      </ul>
    </nav>
    <button class="theme" type="button" aria-label="Switch color theme"><span aria-hidden="true">Dark</span></button>
  </div></header>
  <main id="main">
{curly(body)}
  </main>{footer}
  <script src="/app.js" defer></script>
</body>
</html>
"""


SIZES = {"/prep/": (1280, 860), "/ui-sentinel/desktop": (1440, 900), "/ui-sentinel/": (390, 720)}


def img(src: str, alt: str, eager: bool = False) -> str:
    w, h = next((v for k, v in SIZES.items() if k in src), (1600, 1000))
    loading = "eager" if eager else "lazy"
    return f'<img src="{src}" width="{w}" height="{h}" loading="{loading}" decoding="async" alt="{esc(alt)}">'


# --------------------------------------------------------------------------
# blocks
# --------------------------------------------------------------------------

def block(kind: str, value) -> str:
    if kind == "p":
        return f'<p>{value}</p>'
    if kind == "callout":
        return f'<p class="callout">{value}</p>'
    if kind == "list":
        return '<ul class="bullets">' + "".join(f"<li>{v}</li>" for v in value) + "</ul>"
    if kind == "flow":
        return FLOWS[value]
    if kind == "transcript":
        return transcripts(value)
    if kind == "chart":
        return CHARTS[value]
    if kind == "charts":
        return '<div class="charts">' + "".join(CHARTS[v] for v in value) + "</div>"
    if kind == "diagram":
        return f'<figure class="diagram">{DIAGRAMS[value]}</figure>'
    if kind == "table":
        head = "".join(f'<th scope="col">{esc(h)}</th>' for h in value["head"])
        rows = "".join("<tr>" + "".join((f'<th scope="row">{esc(c)}</th>' if j == 0 else f"<td>{esc(c)}</td>") for j, c in enumerate(r)) + "</tr>" for r in value["rows"])
        return f'<figure class="table"><table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table><figcaption>{esc(value["caption"])}</figcaption></figure>'
    if kind == "stats":
        items = "".join(f'<div><dt>{esc(n)}</dt><dd>{esc(l)}</dd></div>' for n, l in value)
        return f'<dl class="stats">{items}</dl>'
    if kind == "figures":
        figs = "".join(f'<figure class="shot">{img(src, cap)}<figcaption>{cap}</figcaption></figure>' for src, cap in value)
        return f'<div class="shots">{figs}</div>'
    if kind == "decisions":
        out = []
        for d in value:
            out.append(f"""<article class="decision">
  <h3>{d['title']}</h3>
  <p class="decision__instead"><b>Instead of:</b> {d['instead']}</p>
  <p>{d['why']}</p>
</article>""")
        return '<div class="decisions">' + "".join(out) + "</div>"
    if kind == "problems":
        out = []
        for p in value:
            out.append(f"""<article class="problem">
  <h3>{p['title']}</h3>
  <dl>
    <div><dt>Symptom</dt><dd>{p['symptom']}</dd></div>
    <div><dt>Root cause</dt><dd>{p['cause']}</dd></div>
    <div><dt>Fix</dt><dd>{p['fix']}</dd></div>
  </dl>
  <p class="problem__ref">{esc(p['ref'])}</p>
</article>""")
        return '<div class="problems">' + "".join(out) + "</div>"
    raise ValueError(kind)


# --------------------------------------------------------------------------
# case study page
# --------------------------------------------------------------------------

HOME = {p[0]: dict(zip(("slug", "color", "title", "meta", "summary", "did", "links"), p)) for p in PROJECTS}
SMALL = {p[0]: dict(zip(("slug", "title", "meta", "summary", "links", "thumb"), p)) for p in SMALLER}


def plain(text: str) -> str:
    return re.sub(r"<[^>]+>", "", text)


def curly(markup: str) -> str:
    """Turn straight apostrophes in running text into typographic ones; code and transcripts keep theirs."""
    depth, out = 0, []
    for part in re.split(r"(<[^>]+>)", markup):
        if re.match(r"<(code|pre|script)\b", part):
            depth += 1
        elif re.match(r"</(code|pre|script)>", part):
            depth -= 1
        elif not part.startswith("<") and not depth:
            part = re.sub(r"(?<=\w)(?:'|&#x27;)", "\u2019", part)
        out.append(part)
    return "".join(out)


def link_row(links: list[tuple[str, str]], lead: bool = False) -> str:
    """lead: the first link is the one to follow, and is drawn as a button."""
    return '<p class="links">' + "".join(f'<a{" class=button" if lead and i == 0 else ""} href="{u}">{esc(t)}</a>' for i, (t, u) in enumerate(links)) + "</p>"


def case_page(case: dict, nxt: dict) -> str:
    slug = case["slug"]
    info = HOME.get(slug) or SMALL[slug]
    meta = "".join(f'<div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>' for k, v in case["meta"])
    if slug in FIGURES:
        visual = FIGURES[slug]()
    else:
        hero = case["hero"]
        visual = f'<figure class="shot">{img(hero["img"], hero["caption"], eager=True)}<figcaption>{hero["caption"]}</figcaption></figure>'
    toc = "".join(f'<li><a href="#{sid}">{esc(t)}</a></li>' for sid, t, _ in case["sections"])
    sections = ""
    for sid, title, blocks in case["sections"]:
        inner = "".join(block(k, v) for k, v in blocks)
        sections += f'<section id="{sid}" class="sec" aria-labelledby="{sid}-h"><h2 id="{sid}-h">{esc(title)}</h2>{inner}</section>\n'
    n = HOME.get(nxt["slug"]) or SMALL[nxt["slug"]]
    color = info.get("color", "pink")
    body = f"""
    <article class="c-{color}">
      <header class="case wrap split">
        <div class="case__text">
          <h1>{esc(case['title'])}</h1>
          <p class="summary">{info['summary']}</p>
          {link_row(case['links'])}
          <dl class="facts">{meta}</dl>
        </div>
        {visual}
      </header>
      <div class="read wrap">
        <nav class="toc" aria-label="On this page"><ol>{toc}</ol></nav>
        <div class="read__body">
{sections}
        </div>
      </div>
      <nav class="next wrap" aria-label="Next project"><a href="/work/{nxt['slug']}/"><span>Next</span><b>{esc(n['title'])}</b><span class="next__line">{plain(n['summary'])}</span></a></nav>
    </article>"""
    area = next(t[0] for t in TRACKS if slug in t[5] + t[6])
    return page(f"{plain(case['title'])} · Adalyn Lou", plain(info["summary"]), body, area, f"/work/{slug}/", color)


# --------------------------------------------------------------------------
# home
# --------------------------------------------------------------------------

def project(p: dict) -> str:
    did = ""
    for label, text, part in p["did"]:
        tag = f"<span class=\"did__pr\">{label}</span>" if label else ""
        did += f'<li{" class=has-pr" if label else ""}{f" data-part={part}" if part else ""}>{tag}<span>{text}</span></li>'
    return f"""
      <article class="project split c-{p['color']}" id="{p['slug']}" aria-labelledby="{p['slug']}-t">
        <div class="project__text">
          <h2 id="{p['slug']}-t">{p['title']}</h2>
          <p class="meta">{p['meta']}</p>
          <p class="summary">{p['summary']}</p>
          <ul class="did">{did}</ul>
          {link_row(p['links'], lead=True)}
        </div>
        {FIGURES[p.get('figure', p['slug'])]()}
      </article>"""


def home() -> str:
    def area(slug: str, color: str, name: str, rows: list[tuple[str, str]]) -> str:
        items = "".join(f"<li><b>{esc(n)}</b><span>{esc(line)}</span></li>" for n, line in rows)
        return f"""<a class="area c-{color}" href="/{slug}/"><h2>{name}</h2><ul>{items}</ul><div class="area__art" aria-hidden="true">{ART[slug]()}</div></a>"""

    facts = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in [
        ("Now", "M.S. in computer science at Northeastern, GPA 4.0"),
        ("Before", "Product designer for five years, at Comcast and startups"),
        ("Looking for", "Summer 2027 internship"),
        ("Based in", "San Francisco Bay Area"),
    ])
    body = f"""
    <section class="intro intro--home wrap split" aria-labelledby="intro">
      <div>
        <h1 id="intro">Hi, I’m Adalyn.</h1>
        <p class="summary">I build AI infrastructure, AI products and backend systems. Start with the one closest to your team.</p>
      </div>
      <dl class="facts">{facts}</dl>
    </section>
    <section id="work" class="areas wrap" aria-label="Work">{"".join(area(slug, color, name, rows) for slug, color, name, _, rows, *_ in TRACKS)}</section>
    <section class="closing wrap" aria-label="About and contact">
      <div><h2>About me</h2>
        <p>I studied cognitive science at UC San Diego and information experience design at Pratt, then designed products for five years: Xfinity onboarding at Comcast, phone conversations at Slang.AI, an AI log-analysis tool at Designity. In 2026 I went back to school for computer science.</p>
        {link_row([("More about me", "/about/")])}</div>
      <div><h2 id="contact">Contact</h2>
        <p>I’m looking for a summer 2027 internship in AI infrastructure, backend or AI product. If one of these projects is close to what your team does, I’d like to hear about it.</p>
        {link_row([(C.EMAIL, "mailto:" + C.EMAIL), ("LinkedIn", C.LINKEDIN), ("GitHub", C.GITHUB)])}</div>
    </section>"""
    return page("Adalyn Lou, software engineer",
                "AI infrastructure, AI products and backend systems: four pull requests merged into llm-d, a live French course, and an undo for bad deploys on AWS. Looking for a summer 2027 internship.",
                body, "home", "/", foot=False)


# --------------------------------------------------------------------------
# one page per area
# --------------------------------------------------------------------------

def small_item(p: dict) -> str:
    thumb = f"""<a class="thumb" href="{p['links'][0][1]}" tabindex="-1" aria-hidden="true"><img src="{p['thumb'][0]}" width="800" height="500" loading="lazy" decoding="async" alt=""></a>""" if p.get("thumb") else ""
    return f"""<li>{thumb}<h3>{esc(p['title'])}</h3><p class="meta">{esc(p['meta'])}</p><p>{p['summary']}</p>{link_row(p['links']) if p['links'] else ""}</li>"""


def track(slug: str) -> str:
    _, color, name, intro, _, main, more = next(t for t in TRACKS if t[0] == slug)
    projects = [HOME[s] | (SERVICE if (slug, s) == ("backend", "ui-sentinel") else {}) for s in main]
    small = [dict(zip(("title", "meta", "summary"), KV)) | {"links": []} if s == "kv" else SMALL[s] for s in more]
    if slug == "backend":
        small = [{k: v for k, v in p.items() if k != "thumb"} | (dict(zip(("meta", "summary"), RUST)) if p["title"].endswith("Interview Prep") else {}) for p in small]
    smaller = f"""
    <section class="smaller wrap" aria-labelledby="smaller">
      <h2 id="smaller">Smaller projects</h2>
      <ul>{"".join(small_item(p) for p in small)}</ul>
    </section>""" if small else ""
    others = "".join(f'<a class="c-{c}" href="/{s}/"><b>{n}</b><span>{", ".join(esc(x) for x, _ in rows)}</span></a>' for s, c, n, _, rows, *_ in TRACKS if s != slug)
    body = f"""
    <header class="lead wrap"><h1>{name}</h1><p class="summary">{intro}</p></header>
    <section class="wrap" aria-label="Projects">{"".join(project(p) for p in projects)}
    </section>{smaller}
    <nav class="others wrap" aria-label="Other areas">{others}</nav>"""
    return page(f"{name} · Adalyn Lou", plain(intro), body, slug, f"/{slug}/", color)


# --------------------------------------------------------------------------
# about
# --------------------------------------------------------------------------

TOOLKIT = [
    ("Languages", "Python, Go, Java, Rust, TypeScript, SQL"),
    ("Cloud", "AWS (DynamoDB, Lambda, Step Functions, CDK), Kubernetes, Terraform, Docker"),
    ("Backend", "Postgres, FastAPI, Spring Boot, Next.js"),
    ("AI", "vLLM, SGLang, LoRA fine-tuning, tool calling, structured output, evaluation"),
    ("Design", "Figma, design systems, interaction and conversation design, user research"),
]


def about() -> str:
    def rows(items: list[tuple[str, str, str, str]]) -> str:
        return "".join(f'<li><p class="meta">{esc(when)}</p><div><h3>{esc(org)}</h3>{f"<p class=meta>{esc(role)}</p>" if role else ""}{f"<p>{esc(text)}</p>" if text else ""}</div></li>'
                       for when, org, role, text in items)

    course = [("Course project", t, stack, text) for t, stack, text in C.COURSEWORK]
    tools = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in TOOLKIT)
    body = f"""
    <section class="intro wrap split" aria-labelledby="about">
      <h1 id="about">I was a product designer for five years. In 2026 I started a master’s in computer science, and now I build backend and AI infrastructure.</h1>
      <div class="intro__side">
        <p>I studied cognitive science at UC San Diego and information experience design at Pratt. As a designer I worked on Xfinity onboarding at Comcast, phone conversations at Slang.AI, an AI log-analysis tool at Designity and Shopify stores at Dabbers.</p>
        <p>I live in the Bay Area and I’m looking for a summer 2027 internship.</p>
        {link_row([(C.EMAIL, "mailto:" + C.EMAIL), ("LinkedIn", C.LINKEDIN), ("GitHub", C.GITHUB)])}
      </div>
    </section>
    <section class="record wrap" aria-labelledby="exp"><h2 id="exp">Experience</h2><ol>{rows(C.EXPERIENCE)}</ol></section>
    <section class="record wrap" aria-labelledby="edu"><h2 id="edu">Education</h2><ol>{rows(C.EDUCATION)}{rows(course)}</ol></section>
    <section class="record wrap" aria-labelledby="tools"><h2 id="tools">Tools</h2><dl class="facts">{tools}</dl></section>"""
    return page("About · Adalyn Lou", "Five years as a product designer, now a computer science master’s student building backend and AI infrastructure.", body, "about", "/about/")

def write(rel: str, text: str) -> None:
    path = ROOT / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    print("wrote", rel)


def main() -> None:
    write("index.html", home())
    for slug, *_ in TRACKS:
        write(f"{slug}/index.html", track(slug))
    write("about/index.html", about())
    order = list(dict.fromkeys(s for t in TRACKS for s in t[5])) + [p[0] for p in SMALLER]   # "Next" stays inside an area while it can
    cases = sorted(C.CASES, key=lambda c: order.index(c["slug"]))
    for i, case in enumerate(cases):
        write(f"work/{case['slug']}/index.html", case_page(case, cases[(i + 1) % len(cases)]))
    # GitHub Pages has no server redirects, so a renamed case study keeps a small page at its old path.
    for old, new in C.REDIRECTS.items():
        url = f"/work/{new}/"
        write(f"work/{old}/index.html", f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Moved</title>
  <meta name="robots" content="noindex">
  <link rel="canonical" href="{url}">
  <meta http-equiv="refresh" content="0; url={url}">
</head>
<body>
  <p>This page moved to <a href="{url}">{url}</a>.</p>
</body>
</html>
""")


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(TOOLS))
    main()
