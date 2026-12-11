#!/usr/bin/env python3
"""Render the portfolio from tools/content.py into static HTML.

    python tools/build.py

Writes index.html, about/index.html and work/<slug>/index.html. Every page shares
one head, nav and footer, so the system stays consistent.
"""

from __future__ import annotations

import html
import importlib.util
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
try:
    US = load("ui_sentinel")
    C.CASES.insert(1, US.CASE)
except FileNotFoundError:
    pass

from diagrams import DIAGRAMS  # noqa: E402  (tools/ is on sys.path when run as a script)

esc = html.escape


# --------------------------------------------------------------------------
# shell
# --------------------------------------------------------------------------

def page(title: str, desc: str, body: str, current: str, path: str) -> str:
    def nav_link(href: str, label: str, key: str) -> str:
        cur = ' aria-current="page"' if key == current else ""
        return f'<li><a href="{href}"{cur}>{label}</a></li>'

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
  <meta name="theme-color" content="#FFFDF9" media="(prefers-color-scheme: light)">
  <meta name="theme-color" content="#110E0C" media="(prefers-color-scheme: dark)">
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="preload" href="/fonts/fraunces.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/fonts/inter.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="/styles.css">
  <script>(function(){{var t=localStorage.getItem("theme");if(t==="light"||t==="dark")document.documentElement.dataset.theme=t;}})();</script>
</head>
<body>
  <a class="skip" href="#main">Skip to content</a>
  <header class="nav wrap">
    <a class="nav__name" href="/">Adalyn Lou</a>
    <nav aria-label="Primary">
      <ul class="nav__links">
        {nav_link("/#work", "Work", "work")}
        {nav_link("/about/", "About", "about")}
        <li><a href="mailto:{C.EMAIL}">Contact</a></li>
      </ul>
    </nav>
    <button class="theme" type="button" aria-label="Switch color theme"><span class="theme__label" aria-hidden="true">Light</span></button>
  </header>
  <main id="main">
{body}
  </main>
  <footer class="foot wrap">
    <p><a href="mailto:{C.EMAIL}">{C.EMAIL}</a> · <a href="{C.LINKEDIN}">LinkedIn</a> · <a href="{C.GITHUB}">GitHub</a></p>
    <p>Set in Fraunces, Inter and JetBrains Mono. Designed and built by hand, no framework.</p>
  </footer>
  <script src="/app.js" defer></script>
</body>
</html>
"""


def window(inner: str, url: str, cls: str = "") -> str:
    return (f'<div class="window {cls}"><div class="window__bar" aria-hidden="true"><i></i><i></i><i></i>'
            f'<span>{esc(url)}</span></div><div class="window__view">{inner}</div></div>')


SIZES = {"/prep/": (1280, 860), "/ui-sentinel/desktop": (1440, 900), "/ui-sentinel/": (390, 720)}


def img(src: str, alt: str, eager: bool = False) -> str:
    w, h = next((v for k, v in SIZES.items() if k in src), (1600, 1000))
    loading = "eager" if eager else "lazy"
    return f'<img src="{src}" width="{w}" height="{h}" loading="{loading}" decoding="async" alt="{esc(alt)}">'


KUEUE_TRANSCRIPT = [
    ("cmd", 'holmes ask "Why is the Job gpu-train in ml-team stuck Pending?"'),
    ("", ""),
    ("", "The Job gpu-train in namespace ml-team is stuck because"),
    ("", "insufficient GPU quota is available in the ClusterQueue."),
    ("", ""),
    ("dim", "Evidence from Workload job-gpu-train-7bf21:"),
    ("hot", "  QuotaReserved=False"),
    ("", "  insufficient quota for example.com/fake-gpu in flavor"),
    ("", "  default-flavor ... podset request (3) > maximum capacity (2)"),
    ("", ""),
    ("", "Fix: 1. Reduce the Job's GPU request from 3 to 2 (or fewer)"),
    ("", "     2. Increase the ClusterQueue's GPU quota to at least 3"),
    ("root", "ROOT_CAUSE: insufficient_quota"),
]


PHONES = [
    ("/img/ui-sentinel/base.png", "Before", "The product page before the PR."),
    ("/img/ui-sentinel/head.png", "After the agent's PR", "The button is blue; on mobile the price is now cut off."),
    ("/img/ui-sentinel/verdict.png", "UI Sentinel", "One intended change (orange), one regression: price truncated (red)."),
    ("/img/ui-sentinel/pixels.png", "Classic pixel diff", "Everything that moved is red, so the real bug hides."),
]


def phones() -> str:
    items = "".join(
        f'<figure class="phone{" phone--key" if i == 2 else ""}"><div class="phone__img">{img(src, alt)}</div>'
        f'<figcaption><span class="label">{esc(t)}</span>{esc(alt)}</figcaption></figure>'
        for i, (src, t, alt) in enumerate(PHONES))
    return f'<div class="phones">{items}</div>'


def terminal() -> str:
    lines = []
    for kind, text in KUEUE_TRANSCRIPT:
        if kind == "cmd":
            lines.append(f'<span class="tl"><b class="ok">$</b> {esc(text)}</span>')
        elif kind:
            lines.append(f'<span class="tl"><b class="{kind}">{esc(text)}</b></span>' if kind != "dim" else f'<span class="tl dim">{esc(text)}</span>')
        else:
            lines.append(f'<span class="tl">{esc(text) or " "}</span>')
    pre = "\n".join(lines)
    return (f'<div class="term" data-type><pre aria-label="Transcript of a real HolmesGPT run on a kind cluster">{pre}</pre>'
            f'<button class="replay" type="button">Replay</button></div>')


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
        figs = "".join(f'<figure class="shot">{window(img(src, cap), "")}<figcaption>{cap}</figcaption></figure>' for src, cap in value)
        return f'<div class="shots">{figs}</div>'
    if kind == "decisions":
        out = []
        for i, d in enumerate(value, 1):
            out.append(f"""<article class="decision">
  <p class="decision__n">{i:02d}</p>
  <h3>{d['title']}</h3>
  <p class="decision__instead"><span class="label">Instead of</span> {d['instead']}</p>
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
  <p class="problem__ref label">{esc(p['ref'])}</p>
</article>""")
        return '<div class="problems">' + "".join(out) + "</div>"
    raise ValueError(kind)


# --------------------------------------------------------------------------
# case study page
# --------------------------------------------------------------------------

def case_page(case: dict, nxt: dict) -> str:
    meta = "".join(f'<div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>' for k, v in case["meta"])
    links = "".join(f'<a href="{u}">{esc(t)} <span aria-hidden="true">↗</span></a>' for t, u in case["links"])
    hero = case["hero"]
    if hero.get("terminal"):
        visual = window(terminal(), hero["url"], "window--term")
    elif hero.get("phones"):
        visual = phones()
    else:
        visual = window(img(hero["img"], hero["caption"], eager=True), hero["url"])
    g = case["glance"]
    evidence = "".join(f'<li><strong>{esc(n)}</strong><span>{esc(l)}</span></li>' for n, l in g["evidence"])
    toc = "".join(f'<li><a href="#{sid}">{esc(t)}</a></li>' for sid, t, _ in case["sections"])
    sections = ""
    for sid, title, blocks in case["sections"]:
        inner = "".join(block(k, v) for k, v in blocks)
        sections += f'<section id="{sid}" class="cs-section" aria-labelledby="{sid}-h"><h2 id="{sid}-h" class="cs-section__title">{esc(title)}</h2>{inner}</section>\n'

    body = f"""
    <article class="case-study">
      <header class="cs-head wrap">
        <p class="label crumbs"><a href="/#work">Work</a> <span aria-hidden="true">/</span> {esc(case['title'])}</p>
        <p class="label cs-kicker">{esc(case['kicker'])}</p>
        <h1 class="cs-title">{esc(case['title'])}</h1>
        <p class="cs-lead">{case['oneliner']}</p>
        <p class="links">{links}</p>
        <dl class="cs-meta">{meta}</dl>
      </header>

      <figure class="cs-hero wrap">
        {visual}
        <figcaption>{hero['caption']}</figcaption>
      </figure>

      <section class="glance wrap" aria-label="At a glance">
        <div><p class="label">Problem</p><p>{g['problem']}</p></div>
        <div><p class="label">What I built</p><p>{g['built']}</p></div>
        <div><p class="label">Evidence</p><ul class="evidence">{evidence}</ul></div>
      </section>

      <div class="cs-body wrap">
        <nav class="toc" aria-label="On this page"><p class="label">On this page</p><ol>{toc}</ol></nav>
        <div class="cs-content">
{sections}
        </div>
      </div>

      <nav class="next wrap" aria-label="Next project">
        <a href="/work/{nxt['slug']}/"><span class="label">Next project</span><strong>{esc(nxt['title'])}</strong><span class="next__line">{nxt['oneliner']}</span></a>
      </nav>
    </article>"""
    return page(f"{case['title']} · Adalyn Lou", case["oneliner"], body, "work", f"/work/{case['slug']}/")


# --------------------------------------------------------------------------
# home
# --------------------------------------------------------------------------

def home() -> str:
    featured = [c for c in C.CASES if c["featured"]]
    others = [c for c in C.CASES if not c["featured"]]

    def cover(c: dict) -> str:
        if c["hero"].get("phones"):
            return '<div class="phones phones--cover">' + "".join(
                f'<figure class="phone{" phone--key" if i == 2 else ""}"><div class="phone__img">{img(src, alt)}</div><figcaption><span class="label">{esc(t)}</span></figcaption></figure>'
                for i, (src, t, alt) in enumerate(PHONES) if i >= 2) + "</div>"
        if c.get("cover"):
            return window(img(c["cover"], c["cover_alt"]), c["hero"].get("url", ""))
        return window(terminal(), c["hero"]["url"], "window--term")

    feat = ""
    for i, c in enumerate(featured, 1):
        points = "".join(f"<li>{esc(p)}</li>" for p in c["card_points"])
        feat += f"""
        <article class="feature{' feature--flip' if i % 2 == 0 else ''}">
          <a class="feature__visual" href="/work/{c['slug']}/" tabindex="-1" aria-hidden="true">{cover(c)}</a>
          <div class="feature__text">
            <p class="label"><span class="feature__n">{i:02d}</span> {esc(c['kicker'])}</p>
            <h3><a href="/work/{c['slug']}/">{esc(c['title'])}</a></h3>
            <p class="feature__line">{c['oneliner']}</p>
            <ul class="proof">{points}</ul>
            <p class="links"><a href="/work/{c['slug']}/">Read the case study <span aria-hidden="true">→</span></a></p>
          </div>
        </article>"""

    more = ""
    for c in others:
        points = " · ".join(esc(p) for p in c["card_points"])
        more += f"""
        <article class="card">
          <a href="/work/{c['slug']}/" class="card__link">
            <span class="card__img">{img(c['cover'], c['cover_alt'])}</span>
            <span class="label">{esc(c['kicker'])}</span>
            <strong>{esc(c['title'])}</strong>
            <span class="card__line">{c['oneliner']}</span>
            <span class="card__points">{points}</span>
          </a>
        </article>"""

    body = f"""
    <section class="hero wrap" aria-labelledby="hero-title">
      <div class="hero__intro">
        <p class="label">Product designer → software engineer</p>
        <h1 id="hero-title" class="display">Hi, I’m Adalyn.</h1>
        <p class="lead">I design and build software for the moment someone gets stuck, and I try to be <mark class="kind">kind</mark> to them while they are.</p>
      </div>
      <dl class="facts">
        <div class="facts__row"><dt>Now</dt><dd>M.S. Computer Science at Northeastern, GPA 4.0</dd></div>
        <div class="facts__row"><dt>Before</dt><dd>Five years in product design, at Comcast and startups</dd></div>
        <div class="facts__row"><dt>Seeking</dt><dd><span class="dot" aria-hidden="true"></span>Summer 2027 SDE internship</dd></div>
        <div class="facts__row"><dt>Based</dt><dd>San Francisco Bay Area</dd></div>
      </dl>
    </section>

    <section id="work" class="section wrap" aria-labelledby="work-title">
      <div class="section__head">
        <h2 id="work-title" class="title">Selected work</h2>
        <p class="label">{len(C.CASES)} projects · full case studies</p>
      </div>
      <div class="features">{feat}
      </div>
      <h3 class="subhead label">More projects</h3>
      <div class="cards">{more}
      </div>
    </section>

    <section class="section wrap about-teaser" aria-labelledby="about-title">
      <div class="section__head"><h2 id="about-title" class="title">About</h2></div>
      <div class="about-teaser__body">
        <p class="lead">I studied how people think (cognitive science and HCI), then spent five years designing products, from Xfinity onboarding on iOS and Android to conversational flows and an AI telemetry platform. I kept wanting to build the thing myself, so now I do.</p>
        <p class="links"><a href="/about/">More about me <span aria-hidden="true">→</span></a></p>
      </div>
    </section>

    <section id="contact" class="contact wrap" aria-labelledby="contact-title">
      <h2 id="contact-title" class="display display--small">Let’s talk.</h2>
      <p class="lead">I’m looking for a Summer 2027 SDE internship. If your team builds the tools people reach for when they’re stuck, I’d love to hear about it.</p>
      <p class="links links--big"><a href="mailto:{C.EMAIL}">{C.EMAIL}</a><a href="{C.LINKEDIN}">LinkedIn <span aria-hidden="true">↗</span></a><a href="{C.GITHUB}">GitHub <span aria-hidden="true">↗</span></a></p>
    </section>"""
    return page("Adalyn Lou · Product designer who writes the code",
                "Adalyn Lou designs and builds software for the moment someone gets stuck. Five years in product design, now M.S. CS at Northeastern. Seeking a Summer 2027 SDE internship.",
                body, "home", "/")


# --------------------------------------------------------------------------
# about
# --------------------------------------------------------------------------

PATH_ITEMS = [
    ("design", "2015", "UC San Diego", "Cognitive Science, HCI"),
    ("design", "2019", "Pratt Institute", "Information Experience Design"),
    ("design", "2020", "Slang.AI", "Conversation design"),
    ("design", "2021", "Comcast / Xfinity", "Product design"),
    ("design", "2021", "Designity", "AI telemetry UX"),
    ("design", "2024", "Dabbers", "UX and Shopify frontend"),
    ("eng", "2026", "Northeastern", "M.S. CS, GPA 4.0"),
    ("next", "2027", "Your team?", "SDE intern, summer"),
]


def about() -> str:
    path = "".join(f'<li data-phase="{p}"><span class="label">{y}</span><strong>{esc(o)}</strong><span>{esc(r)}</span></li>' for p, y, o, r in PATH_ITEMS)
    exp = "".join(f'<li><p class="label">{esc(d)}</p><div><h3>{esc(org)} <span>· {esc(role)}</span></h3><p>{esc(text)}</p></div></li>' for d, org, role, text in C.EXPERIENCE)
    edu = "".join(f'<li><p class="label">{esc(d)}</p><div><h3>{esc(org)}</h3><p>{esc(deg)}</p>{f"<p class=small>{esc(extra)}</p>" if extra else ""}</div></li>' for d, org, deg, extra in C.EDUCATION)
    course = "".join(f'<li><p class="label">Course project</p><div><h3>{esc(t)}</h3><p class="small">{esc(stack)}</p><p>{esc(text)}</p></div></li>' for t, stack, text in C.COURSEWORK)
    body = f"""
    <section class="about-hero wrap" aria-labelledby="about-h">
      <p class="label">About</p>
      <h1 id="about-h" class="display display--small">Designer first. Engineer now. Both, on purpose.</h1>
      <div class="about-story">
        <p class="lead">I started in cognitive science, studying how people think and where they get confused. That led to five years of product design: onboarding for Xfinity on iOS and Android, conversational flows at Slang.AI, workflows for an AI telemetry platform, and storefronts I designed and built.</p>
        <p>The part I loved most was always the handoff, when a design meets the system underneath it. So I went back to school for computer science, and now I build the whole thing: the interface, the data model, the agent, the tests. Design taught me to start from the person who is stuck. Engineering lets me follow through until it actually works for them.</p>
        <p>What ties my projects together: an AI tutor that remembers your mistakes, an on-call agent that explains a stuck job with evidence, and checks that keep AI-written UI changes honest. Each one is about earning trust from someone who is having a hard moment.</p>
      </div>
    </section>

    <section class="section wrap" aria-labelledby="path-title">
      <div class="section__head"><h2 id="path-title" class="title">The path here</h2><p class="label">2015 — 2027</p></div>
      <div class="path" data-path>
        <svg class="path__line" aria-hidden="true"></svg>
        <ol class="path__list">{path}</ol>
        <p class="path__phase label"><span>Designing</span><span>Engineering</span></p>
      </div>
    </section>

    <section class="section wrap" aria-labelledby="exp-title">
      <div class="section__head"><h2 id="exp-title" class="title">Experience</h2></div>
      <ol class="timeline">{exp}</ol>
    </section>

    <section class="section wrap" aria-labelledby="edu-title">
      <div class="section__head"><h2 id="edu-title" class="title">Education</h2></div>
      <ol class="timeline">{edu}{course}</ol>
    </section>

    <section class="section wrap" aria-labelledby="toolkit-title">
      <div class="section__head"><h2 id="toolkit-title" class="title">Toolkit</h2></div>
      <div class="toolkit">
        <div><p class="label">Engineering</p><ul><li>Python · Java · Rust · TypeScript · JavaScript</li><li>Kubernetes · AWS · Terraform · Docker</li><li>Next.js · Spring Boot · Tauri · Postgres</li><li>pytest · JUnit · Vitest · Playwright</li></ul></div>
        <div><p class="label">AI systems</p><ul><li>LLM tool calling and structured outputs</li><li>Agents and orchestration</li><li>RAG · MCP</li><li>Evaluation design</li></ul></div>
        <div><p class="label">Design</p><ul><li>Figma and design systems</li><li>Interaction and conversation design</li><li>User research and usability</li><li>Product analytics</li></ul></div>
      </div>
    </section>

    <section id="contact" class="contact wrap" aria-labelledby="contact-title">
      <h2 id="contact-title" class="display display--small">Let’s talk.</h2>
      <p class="lead">I’m looking for a Summer 2027 SDE internship.</p>
      <p class="links links--big"><a href="mailto:{C.EMAIL}">{C.EMAIL}</a><a href="{C.LINKEDIN}">LinkedIn <span aria-hidden="true">↗</span></a><a href="{C.GITHUB}">GitHub <span aria-hidden="true">↗</span></a></p>
    </section>"""
    return page("About · Adalyn Lou", "From cognitive science and five years of product design to software engineering.", body, "about", "/about/")


def write(rel: str, text: str) -> None:
    path = ROOT / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    print("wrote", rel)


def main() -> None:
    write("index.html", home())
    write("about/index.html", about())
    cases = C.CASES
    for i, case in enumerate(cases):
        write(f"work/{case['slug']}/index.html", case_page(case, cases[(i + 1) % len(cases)]))


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(TOOLS))
    main()
