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
    C.CASES.insert(2, load("llmd").CASE)
except FileNotFoundError:
    pass
# Home order: TCF, UI Sentinel, llm-d, Kueue, then Unwrite; the non-featured projects follow under "More projects".
C.CASES.insert(next(i for i, c in enumerate(C.CASES) if c["slug"] == "kueue-toolset") + 1, load("unwrite").CASE)

from components import terminal_switch  # noqa: E402  (tools/ is on sys.path)
from diagrams import DIAGRAMS  # noqa: E402
from flowdefs import FLOWS  # noqa: E402
from charts import CHARTS  # noqa: E402
import toys  # noqa: E402

esc = html.escape


# --------------------------------------------------------------------------
# shell
# --------------------------------------------------------------------------

def page(title: str, desc: str, body: str, current: str, path: str, color: str = "yellow", script: str = "") -> str:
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
  <header class="nav"><div class="nav__in wrap">
    <a class="nav__name" href="/">Adalyn Lou</a>
    <nav aria-label="Primary">
      <ul class="nav__links">
        {nav_link("/#work", "Work", "work")}
        {nav_link("/about/", "About", "about")}
        <li><a href="mailto:{C.EMAIL}">Contact</a></li>
      </ul>
    </nav>
    <button class="theme" type="button" aria-label="Switch color theme"><span class="theme__label" aria-hidden="true">Light</span></button>
  </div></header>
  <main id="main">
{body}
  </main>
  <footer class="foot wrap">
    <p><a href="mailto:{C.EMAIL}">{C.EMAIL}</a> · <a href="{C.LINKEDIN}">LinkedIn</a> · <a href="{C.GITHUB}">GitHub</a></p>
    <p>Plain HTML, CSS and JavaScript. Set in Gabarito and Google Sans Flex.</p>
  </footer>
  <script src="/app.js" defer></script>{script}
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
        figs = "".join(f'<figure class="shot">{window(img(src, cap), "")}<figcaption>{cap}</figcaption></figure>' for src, cap in value)
        return f'<div class="shots">{figs}</div>'
    if kind == "decisions":
        out = []
        for d in value:
            out.append(f"""<article class="decision">
  <h3>{d['title']}</h3>
  <p class="decision__instead"><span class="label">Instead of</span> {d['instead']}</p>
  <p>{d['why']}</p>
</article>""")
        return '<div class="decisions">' + "".join(out) + "</div>"
    if kind == "problems":
        out = []
        for p in value:
            out.append(f"""<article class="problem" data-glow>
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
    links = "".join(f'<a class="btn{" btn--primary" if i == 0 else ""}" href="{u}">{esc(t)} <span aria-hidden="true">↗</span></a>' for i, (t, u) in enumerate(case["links"]))
    hero = case["hero"]
    if hero.get("terminal"):
        visual = terminal_switch(window, hero["terminal"])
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
      <header class="cs-head band"><div class="wrap">
        <p class="crumbs"><a href="/#work"><span aria-hidden="true">←</span> All projects</a></p>
        <h1 class="cs-title">{esc(case['title'])}</h1>
        <p class="cs-lead">{case['oneliner']}</p>
        <p class="actions">{links}</p>
      </div></header>
      <dl class="cs-meta wrap">{meta}</dl>

      <figure class="cs-hero wrap">
        {visual}
        <figcaption>{hero['caption']}</figcaption>
      </figure>

      <section class="glance wrap" data-glow aria-label="At a glance">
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

      <nav class="next band c-{COLORS.get(nxt['slug'], 'yellow')}" aria-label="Next project">
        <a class="wrap" href="/work/{nxt['slug']}/"><span class="label">Next project</span><strong>{esc(nxt['title'])}</strong><span class="next__line">{nxt['oneliner']}</span></a>
      </nav>
    </article>"""
    return page(f"{case['title']} · Adalyn Lou", case["oneliner"], body, "work", f"/work/{case['slug']}/", COLORS.get(case["slug"], "yellow"))


# --------------------------------------------------------------------------
# home
# --------------------------------------------------------------------------

LLMD = "https://github.com/llm-d/"
COLORS = {"llm-d": "blue", "unwrite": "tomato", "ui-sentinel": "pink", "kueue-toolset": "green", "tcf-french-learning-platform": "lilac"}


def band(slug: str, title: str, text: str, number: str, visual: str, extra: str = "", flip: bool = False) -> str:
    more = f'<a class="push push--on" href="/work/{slug}/">How it works</a>{extra}'
    return f"""
    <section class="band c-{COLORS[slug]}{' band--flip' if flip else ''}" aria-labelledby="{slug}-t"><div class="wrap band__in">
      <div class="band__text">
        <h2 id="{slug}-t">{title}</h2>
        {text}
        {number}
        <p class="actions">{more}</p>
      </div>
      {visual}
    </div></section>"""


def big(number: str, label: str) -> str:
    return f'<p class="big"><b>{number}</b><span>{label}</span></p>'


def home() -> str:
    others = [c for c in C.CASES if not c["featured"]]
    prs = ", ".join(f'<a href="{LLMD}{repo}/pull/{n}">#{n}</a>' for repo, n in
                    [("llm-d-inference-sim", 1040), ("llm-d-inference-sim", 1094), ("llm-d-inference-sim", 1108), ("llm-d-autoscaling", 1717)])
    small = "".join(f"""<li><a href="/work/{c['slug']}/"><span class="extras__img">{img(c['cover'], c['cover_alt'])}</span>
          <strong>{esc(c['title'])}</strong><span>{c['oneliner']}</span></a></li>""" for c in others)
    body = f"""
    <section class="hero band c-yellow" aria-labelledby="hero-title"><div class="wrap band__in">
      <div class="band__text">
        <h1 id="hero-title">Adalyn Lou</h1>
        <p class="hero__lead">I build backend and AI infrastructure. I was a product designer for five years before that, so the projects on this page come with buttons. Go ahead, break them.</p>
        <p>I’m doing an M.S. in computer science at Northeastern (GPA 4.0), I live in the Bay Area, and I’m looking for a summer 2027 internship.</p>
        <p class="actions"><a class="push push--on" href="mailto:{C.EMAIL}">Email me</a><a class="push push--line" href="{C.GITHUB}">GitHub</a><a class="push push--line" href="{C.LINKEDIN}">LinkedIn</a></p>
      </div>
      {toys.stream()}
    </div></section>
    <div id="work">
    {band("llm-d", "llm-d",
          "<p>llm-d is an open-source project for running LLMs on Kubernetes, founded by Red Hat, Google Cloud, IBM Research, NVIDIA and CoreWeave.</p>"
          "<p>I fixed its autoscaling advisor, which trusted a wait-time metric that logs a rejected request as almost no wait. The worse the overload got, the better the number looked. I also taught its vLLM simulator to drop a stream halfway, so the bug above can be tested without a GPU.</p>",
          big("4", f"pull requests merged: {prs}"), toys.load())}
    {band("unwrite", "Unwrite",
          "<p>A bad deploy sets prices to $0 while people are shopping. You could put the table back the way it was, but that also wipes out every order placed since.</p>"
          "<p>Unwrite takes out only the bad writes, while traffic keeps coming, and lists the orders a person should look at.</p>",
          '<dl class="versus"><div><dt>Unwrite</dt><dd style="--w:0"><b>0</b></dd></div><div><dt>AWS revert-export</dt><dd style="--w:1"><b>723 to 861</b></dd></div></dl><p class="versus__note">Records left wrong with no warning, two runs each on AWS</p>',
          toys.shop(), flip=True)}
    {band("ui-sentinel", "UI Sentinel",
          "<p>Coding agents open UI pull requests now, and sometimes they break things nobody asked them to touch. Screenshot diffs don’t help much, because the change you asked for lights up too.</p>"
          "<p>UI Sentinel compares the page with what the pull request was supposed to do and flags the rest.</p>",
          big("10 of 11", "regressions caught on pages it had never seen. A pixel diff caught 2, with 302 false alarms to UI Sentinel’s 22."), toys.spot())}
    {band("kueue-toolset", "Kueue toolset",
          "<p>Kueue decides which GPU and batch jobs get to run on a cluster. When it holds one back, all you see is “Pending”.</p>"
          "<p>I wrote six tools that let HolmesGPT, an AI on-call agent, dig through the queues and quotas and say why. They can read the cluster but can’t change it.</p>",
          "", toys.jobs(), flip=True)}
    {band("tcf-french-learning-platform", "TCF French",
          "<p>A free French course for the TCF Canada exam, from beginner to B2. It remembers what you got wrong and picks the next lesson from that.</p>"
          "<p>The AI suggests corrections. The app throws out any that don’t quote what you actually wrote, and the AI never writes to your record.</p>",
          big("24% to 0.6%", "failed calls on the small model I’m testing as its grader, once I found out why it kept filling answers with blank space"),
          '<a class="screen" href="https://frenchlearningplatform.vercel.app">' + img("/img/tcf/today.jpg", "The Today screen: next lesson, daily goal and weak spots") + "</a>",
          '<a class="push push--line" href="https://frenchlearningplatform.vercel.app">Try it, no account needed</a>')}
    </div>

    <section class="extras wrap" aria-labelledby="extras-t">
      <h2 id="extras-t">Smaller things</h2>
      <ul>{small}</ul>
    </section>

    <section id="contact" class="band c-yellow bye"><div class="wrap">
      <h2>Hiring for summer 2027?</h2>
      <p class="hero__lead">I’d like to work on backend or AI infrastructure. <a href="mailto:{C.EMAIL}">{C.EMAIL}</a> is the fastest way to reach me, and there’s more <a href="/about/">about me here</a>.</p>
    </div></section>"""
    return page("Adalyn Lou · Software engineer",
                "Adalyn Lou builds backend and AI infrastructure, after five years as a product designer. Break the projects yourself. Looking for a summer 2027 internship.",
                body, "home", "/", script='\n  <script src="/toys.js" defer></script>')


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
    ("next", "2027", "Your team?", "SWE intern, summer"),
]


def about() -> str:
    path = "".join(f'<li data-phase="{p}"><span class="label">{y}</span><strong>{esc(o)}</strong><span>{esc(r)}</span></li>' for p, y, o, r in PATH_ITEMS)
    exp = "".join(f'<li><p class="label">{esc(d)}</p><div><h3>{esc(org)} <span>· {esc(role)}</span></h3><p>{esc(text)}</p></div></li>' for d, org, role, text in C.EXPERIENCE)
    edu = "".join(f'<li><p class="label">{esc(d)}</p><div><h3>{esc(org)}</h3><p>{esc(deg)}</p>{f"<p class=small>{esc(extra)}</p>" if extra else ""}</div></li>' for d, org, deg, extra in C.EDUCATION)
    course = "".join(f'<li><p class="label">Course project</p><div><h3>{esc(t)}</h3><p class="small">{esc(stack)}</p><p>{esc(text)}</p></div></li>' for t, stack, text in C.COURSEWORK)
    body = f"""
    <section class="about-hero band c-yellow" aria-labelledby="about-h"><div class="wrap">
      <h1 id="about-h" class="display">About me</h1>
      <div class="about-story">
        <p class="lead">I studied cognitive science at UC San Diego and information experience design at Pratt, then worked as a product designer for five years: Xfinity onboarding at Comcast, conversation flows at Slang.AI, an AI log-analysis tool at Designity, and Shopify storefronts at Dabbers.</p>
        <p>My favorite part was always the handoff, where a design meets the system underneath. I kept wanting to build that side too, so in 2026 I went back to school for computer science at Northeastern.</p>
        <p>Most of what I build now is backend and infrastructure. The designer still shows, mostly in how much I care what a tool tells you when something has gone wrong, since that’s usually when people are reading it.</p>
      </div>
    </div></section>

    <section class="section wrap" aria-labelledby="path-title">
      <div class="section__head"><h2 id="path-title" class="title">The path here</h2><p class="label">2015 to 2027</p></div>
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
        <div><p class="label">Engineering</p><ul><li>Python · Go · Java · Rust · TypeScript</li><li>AWS: DynamoDB · Lambda · Step Functions · CDK</li><li>Kubernetes · Terraform · Docker</li><li>Next.js · Spring Boot · Tauri · Postgres</li><li>vLLM · SGLang · Prometheus</li></ul></div>
        <div><p class="label">AI systems</p><ul><li>LLM tool calling and structured outputs</li><li>Agents and orchestration</li><li>RAG · MCP</li><li>Evaluation design</li></ul></div>
        <div><p class="label">Design</p><ul><li>Figma and design systems</li><li>Interaction and conversation design</li><li>User research and usability</li><li>Product analytics</li></ul></div>
      </div>
    </section>

    <section id="contact" class="contact wrap" aria-labelledby="contact-title">
      <h2 id="contact-title" class="display display--small">Get in touch</h2>
      <p class="lead">I’m looking for a summer 2027 internship in backend or AI infrastructure.</p>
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
