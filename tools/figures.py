"""The figure beside each project. Every one is drawn from that project's own results.

Plain HTML and CSS, so the text stays text and the layout can reflow on a phone. Where a figure
has a switch, all states are in the page and app.js only changes which one is showing.
"""

from __future__ import annotations

from html import escape as esc


def plate(key: str, color: str, title: str, body: str, caption: str, control: str = "") -> str:
    return (f'<figure class="plate c-{color}" data-fig="{key}"><div class="plate__head"><p class="plate__title">{title}</p>{control}</div>'
            f'{body}<figcaption>{caption}</figcaption></figure>')


def switch(label: str, options: list[tuple[str, str]]) -> str:
    buttons = "".join(f'<button type="button" data-to="{k}" aria-pressed="{"true" if i == 0 else "false"}">{esc(t)}</button>'
                      for i, (k, t) in enumerate(options))
    return f'<div class="switch" role="group" aria-label="{esc(label)}">{buttons}</div>'


# --------------------------------------------------------------------------
# llm-d: the request the four pull requests touch. Behavior from the simulator's docs/configuration.md
# and docs/api.md; 95% is the attainment in #1717's simulation at 20 times the load.
# --------------------------------------------------------------------------

BREAKS = [
    ("disconnect", "Disconnect", "The connection drops. No <code>[DONE]</code>."),
    ("error_event", "Error frame", "An internal server error arrives in the stream, then <code>[DONE]</code>."),
    ("abort", "Abort", "The choice ends with finish reason <code>abort</code>."),
    ("stall", "Stall", "Nothing more arrives and the connection stays open."),
]


def _cells(kind: str, n: int) -> str:
    return f'<i class="tk tk--{kind}"></i>' * n


def llmd() -> str:
    notes = "".join(f'<p data-state="{k}"{"" if i == 0 else " hidden"}><code>X-Stream-Failure: {k};after=8</code><span>{text}</span></p>'
                    for i, (k, _, text) in enumerate(BREAKS))
    body = f"""
    <div class="stream" data-part="1040 1108">
      <p class="stream__h">First request</p>
      <div class="tokens" role="img" aria-label="Six prompt tokens, eight answer tokens received with their IDs, then the stream breaks and eight tokens are lost.">
        {_cells("prompt", 6)}{_cells("got", 8)}{_cells("lost", 8)}<b class="cut"></b>
        <span class="s6">prompt</span><span class="s8">received, with IDs</span><span class="s8">never sent</span>
      </div>
      <div class="stream__note">{notes}</div>
    </div>
    <div class="stream" data-part="1094">
      <p class="stream__h">Retry</p>
      <div class="tokens" role="img" aria-label="The retry sends the prompt and the eight received tokens back as IDs, and the answer continues from there.">
        {_cells("prompt", 6)}{_cells("got", 8)}{_cells("new", 8)}
        <span class="s14">sent as token IDs</span><span class="s8">the rest</span>
      </div>
    </div>
    <div class="stream" data-part="1717">
      <p class="stream__h">Autoscaling check at 20 times the load</p>
      <div class="tokens tokens--20" role="img" aria-label="Of twenty requests, one is served and nineteen are rejected.">
        {_cells("got", 1)}{_cells("no", 19)}
        <span class="s1">served</span><span class="s19">rejected, and logged as almost no wait</span>
      </div>
      <dl class="pairs"><div><dt>Before</dt><dd>reads 95% on time</dd></div><div><dt>After</dt><dd>counts all 19 as misses</dd></div></dl>
    </div>"""
    return plate("llmd", "blue", "One request, and what I changed along the way", body,
                 "Behavior as documented in the simulator. The 95% is from the simulation in #1717.",
                 switch("How the stream breaks", [(k, t) for k, t, _ in BREAKS]))


# --------------------------------------------------------------------------
# resume-verify: results/results_bi1.jsonl, one row per prompt, one mark per cut.
# "r" marks a cut made while the model was still reasoning, "c" one made in the answer.
# --------------------------------------------------------------------------

RESUMES = [
    ("Thinking on", [("math", "rrrrrr", 1500), ("logic", "rrrrrr", 1500), ("code", "rrrrrr", 1500), ("planning", "rrrrrr", 1500),
                     ("counting", "rrrrrc", 1129), ("explaining", "rrrrcc", 558)]),
    ("Thinking off", [("a list", "cccccc", 164), ("prose", "cccccc", 114), ("whitespace", "cccccc", 78), ("JSON", "cccccc", 52)]),
]


def resume() -> str:
    rows = ""
    for group, prompts in RESUMES:
        rows += f'<tr class="cuts__group"><th scope="rowgroup" colspan="8">{group}</th></tr>'
        for name, cuts, n in prompts:
            cells = "".join(
                f'<td class="{"in-r" if c == "r" else "in-c"}"><i></i><span class="vh">{"cut while reasoning, text resume differs" if c == "r" else "text resume matches"}; token ID resume matches</span></td>'
                for c in cuts)
            rows += f'<tr><th scope="row">{name}</th>{cells}<td class="cuts__n">{n:,}</td></tr>'
    body = f"""
    <table class="cuts">
      <thead><tr><th scope="col"><span class="vh">Prompt</span></th>{"".join(f'<th scope="col">{p}%</th>' for p in (5, 20, 40, 60, 80, 95))}<th scope="col" class="cuts__n">tokens</th></tr></thead>
      <tbody>{rows}</tbody>
    </table>
    <p class="key"><span><i class="dot-same"></i>same answer</span><span><i class="dot-diff"></i>different answer</span><span><i class="sw-r"></i>cut while still reasoning</span></p>
    <p class="plate__say" data-state="text"><b>27 of 60 match.</b> None of the 33 cut during reasoning do.</p>
    <p class="plate__say" data-state="ids" hidden><b>60 of 60 match,</b> wherever the cut was made.</p>"""
    return plate("resume", "yellow", "10 answers, each cut at six points and resumed", body,
                 "Qwen3-1.7B on vLLM 0.35 with batch-invariant mode on. Columns are how far into the answer it was cut.",
                 switch("Resume the answer from", [("text", "From text"), ("ids", "From token IDs")]))


# --------------------------------------------------------------------------
# Unwrite: the worked example is the replay diagram in the case study; the counts are the two S1 runs
# on AWS (results/aws/runs.jsonl): 299 good writes lost + 562 copies unflagged, 302 + 421, and 0, 0.
# --------------------------------------------------------------------------

def unwrite() -> str:
    def cell(text: str, ok: bool) -> str:
        return f"<td>{text}</td>" if ok else f'<td class="bad"><span>{text}<b class="vh"> (wrong)</b></span></td>'

    rows = [("Price", "$20", ("$20", True), ("$20", True)),
            ("Stock, after one sale", "49", ("50", False), ("49", True)),
            ("Title, edited since", "new", ("old", False), ("new", True)),
            ("Order placed at $0", "ask a person", ("no warning", False), ("flagged", True))]
    trs = "".join(f'<tr><th scope="row">{n}</th><td>{want}</td>{cell(*theirs)}{cell(*mine)}</tr>' for n, want, theirs, mine in rows)

    def bar(name: str, lost: int, copied: int) -> str:
        total = lost + copied
        inner = (f'<span class="lost" style="--w:{lost / 861:.4f}"><em>{lost}</em></span><span class="copied" style="--w:{copied / 861:.4f}"><em>{copied}</em></span>'
                 if total else "")
        return f'<div class="wrong__row"><dt>{name}</dt><dd><span class="wrong__bar">{inner}</span><b>{total}</b></dd></div>'

    body = f"""
    <table class="undo">
      <thead><tr><td></td><th scope="col">Should be</th><th scope="col">revert-export</th><th scope="col">Unwrite</th></tr></thead>
      <tbody>{trs}</tbody>
    </table>
    <div class="wrong">
      <p class="plate__title">Records left wrong with no warning, two runs each on AWS</p>
      <dl>{bar("revert-export", 299, 562)}{bar("", 302, 421)}{bar("Unwrite", 0, 0)}{bar("", 0, 0)}</dl>
      <p class="key"><span><i class="sw-lost"></i>good write lost</span><span><i class="sw-copied"></i>copied a bad value</span></p>
    </div>"""
    return plate("unwrite", "tomato", "A deploy sets a price to $0 while people are buying. Then it gets undone.", body,
                 "revert-export is the undo tool in AWS’s Bulk Executor. Eight threads kept writing during each repair.")


# --------------------------------------------------------------------------
# UI Sentinel: boxes sit where the two tools put them on this page (img/ui-sentinel/{verdict,pixels}.png);
# counts are from the held-out pages in docs/research/eval-v2-heldout-results.md.
# --------------------------------------------------------------------------

CROP = (0, 352, 390, 260)  # x, y, w, h of the visible part of the 390px page


def _boxes(items: list[tuple[int, int, int, int, str]]) -> str:
    x0, y0, w, h = CROP
    out = ""
    for x, y, bw, bh, kind in items:
        style = f"left:{(x - x0) / w:.2%};top:{(y - y0) / h:.2%};width:{bw / w:.2%};height:{min(bh, y0 + h - y + 8) / h:.2%}"
        out += f'<span class="box box--{kind}" style="{style}"></span>'
    return out


def _marks(n: int, per_row: int = 38, size: int = 5, gap: int = 3) -> str:
    step = size + gap
    rows = (n - 1) // per_row + 1
    rects = "".join(f'<rect x="{i % per_row * step}" y="{i // per_row * step}" width="{size}" height="{size}"/>' for i in range(n))
    w, h = per_row * step - gap, rows * step - gap
    return f'<svg class="marks" viewBox="0 0 {w} {h}" style="max-width:{w}px" aria-hidden="true">{rects}</svg>'


def _dots(n: int, of: int) -> str:
    return '<span class="dots" aria-hidden="true">' + "".join(f'<i class="{"on" if i < n else ""}"></i>' for i in range(of)) + "</span>"


def sentinel() -> str:
    def side(name: str, alt: str, boxes: str, key: str, found: int, alarms: int) -> str:
        return f"""<div class="review">
        <p class="review__name">{name}</p>
        <div class="review__shot"><img src="/img/ui-sentinel/lamp.png" width="780" height="520" loading="lazy" decoding="async" alt="{alt}">{boxes}</div>
        <p class="key">{key}</p>
        <dl><div><dt>Bugs found</dt><dd><b>{found} of 11</b>{_dots(found, 11)}</dd></div>
        <div><dt>False alarms</dt><dd><b>{alarms}</b>{_marks(alarms)}</dd></div></dl>
      </div>"""

    mine = _boxes([(20, 443, 65, 40, "bug"), (94, 437, 129, 52, "want")])
    pixel = _boxes([(18, 437, 351, 52, "bug"), (18, 504, 351, 169, "bug")])
    body = f"""<div class="reviews">
      {side("UI Sentinel", "The lamp page on a phone. The price is boxed as cut off and the button is boxed as the change that was asked for.", mine,
            '<span><i class="sw-bug"></i>price cut off</span><span><i class="sw-want"></i>asked for</span>', 10, 22)}
      {side("Pixel diff", "The same page. One box covers the whole price and button row and another covers the description.", pixel,
            '<span><i class="sw-bug"></i>pixels changed</span>', 2, 302)}
    </div>"""
    return plate("sentinel", "pink", "The pull request was asked to make “Buy now” blue. On phones it also cut off the price.", body,
                 "The page is one of my test cases. Counts are from nine pull requests on pages the tool had not seen before.")


# --------------------------------------------------------------------------
# Kueue: three real HolmesGPT runs on a kind cluster (components.SCENARIOS has the longer transcripts).
# --------------------------------------------------------------------------

HOPS = [("Job", "kubectl"), ("Workload", "find_workload"), ("LocalQueue", "get_queue_chain"), ("ClusterQueue", "get_queue_chain")]
STUCK = [
    ("quota", "Too few GPUs",
     ["gpu-train is Pending", "QuotaReserved: False", "", "asked for 3 GPUs, maximum capacity is 2"],
     "insufficient_quota", "Ask for 2 GPUs, or raise the queue’s quota to 3."),
    ("typo", "Typo in a queue name",
     ["nightly-eval is Pending", "", "team-c-queue points to gpu-cluster-qeue", "ClusterQueueDoesNotExist"],
     "queue_misconfigured", "Point team-c-queue at gpu-cluster-queue."),
    ("preempt", "Bumped by another job",
     ["lowpri-sweep was running, now Pending", "Evicted: preempted by highpri-train", "", "1 more GPU needed"],
     "preempted_by_higher_priority", "highpri-train has priority 1000, lowpri-sweep has 100."),
]


def kueue() -> str:
    states = ""
    for i, (key, _, facts, cause, fix) in enumerate(STUCK):
        hops = "".join(f'<li{"" if fact else " class=is-quiet"}><span class="hop__what">{kind}</span><span class="hop__fact">{esc(fact) or "not the cause"}</span><code>{tool}</code></li>'
                       for (kind, tool), fact in zip(HOPS, facts))
        states += (f'<div class="hops" data-state="{key}"{"" if i == 0 else " hidden"}><ol>{hops}</ol>'
                   f'<p class="answer"><span>The agent’s answer</span><code>{cause}</code><b>{fix}</b></p></div>')
    return plate("kueue", "green", "Three stuck jobs, and what the agent found at each step", states,
                 "Messages from real runs on a test cluster, shortened. On the right is the tool that reads each object.",
                 switch("Why the job is stuck", [(k, t) for k, t, *_ in STUCK]))


def tcf() -> str:
    body = ('<a class="screen" href="https://frenchlearningplatform.vercel.app"><img src="/img/tcf/today-plan.jpg" width="838" height="784" loading="lazy" decoding="async" '
            'alt="The app’s Today page: the next lesson, a 30-minute session length, and a plan with a lesson, new words and a writing task."></a>')
    return plate("tcf", "lilac", "The Today page, on a learner’s first day", body,
                 "From the live app. Once there are mistakes and reviews, the plan is built from those.")


FIGURES = {"llm-d": llmd, "resume-verify": resume, "unwrite": unwrite, "ui-sentinel": sentinel,
           "kueue-toolset": kueue, "tcf-french-learning-platform": tcf}
