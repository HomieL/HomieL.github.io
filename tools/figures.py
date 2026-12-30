"""The figure beside each project: the requests, answers, tables and screens the project itself produced.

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
# llm-d: output captured on 2026-12-30 from the simulator's main branch, in echo mode with a dummy model
# and X-Stream-Failure: <type>;after=4. The query is peak_query() in #1717, with the metric name cut.
# --------------------------------------------------------------------------

CHUNKS = [("Rolling ", 2374237494), ("deploys ", 513680373), ("can ", 3421906847), ("drop ", 3147695556)]
BREAKS = [
    ("disconnect", "Disconnect", ["curl: (18) transfer closed with outstanding read data remaining"]),
    ("error_event", "Error frame", ['data: {"error":{"message":"Internal server error", … "code":500}}', "data: [DONE]"]),
    ("abort", "Abort", ['data: {"finish_reason":"abort","delta":{}}', "data: [DONE]"]),
    ("stall", "Stall", ["(nothing more arrives, and the connection stays open)"]),
]


def _line(html: str, cls: str = "") -> str:
    return f'<span class="ln{" " + cls if cls else ""}">{html}</span>'


def _chunk(word: str, tid: int) -> str:
    return f'data: {{"delta":{{"content":"{word}"}},<mark>"token_ids":[{tid}]</mark>}}'


def llmd() -> str:
    head = "".join(f'<span class="ln" data-state="{k}"{"" if i == 0 else " hidden"}><mark>X-Stream-Failure: {k};after=4</mark></span>' for i, (k, *_) in enumerate(BREAKS))
    tail = "".join(f'<span class="tail" data-state="{k}"{"" if i == 0 else " hidden"}>{"".join(_line(esc(t, quote=False), "ln--end") for t in lines)}</span>' for i, (k, _, lines) in enumerate(BREAKS))
    ids = ",".join(str(t) for _, t in CHUNKS)
    body = f"""
    <div class="part" data-part="1040 1108">
      <pre class="wire">{head}{"".join(_line(_chunk(w, t)) for w, t in CHUNKS)}{tail}</pre>
    </div>
    <div class="part" data-part="1094">
      <p class="part__h">The retry sends those tokens back as its prompt</p>
      <pre class="wire">{_line(f'"kv_transfer_params":{{<mark>"prompt_token_ids":[…,{ids}]</mark>}}')}</pre>
    </div>
    <div class="part" data-part="1717">
      <p class="part__h">The scaling check, with rejected requests counted as late</p>
      <pre class="wire">{_line('sum by (le) (rate(…_bucket{<mark>outcome!~"Rejected.*"</mark>}[2m])')}{_line('or rate(…_bucket{le="+Inf"}[2m]))', "ln--in")}</pre>
    </div>"""
    return plate("llmd", "blue", "A stream that breaks after four tokens", body,
                 "Captured from the simulator, with repeated fields cut. The query is from #1717, where a simulation at 20 times the load had read 95% on time.",
                 switch("How the stream breaks", [(k, t) for k, t, _ in BREAKS]))


# --------------------------------------------------------------------------
# resume-verify: the "math" prompt cut at token 75, from results/results_bi1.jsonl (A_sample, A_prompt_tail_*,
# C_equal). Counts are the table in RESULTS.md, batch invariance on.
# --------------------------------------------------------------------------

def resume() -> str:
    body = """
    <p class="ask">“A train leaves at 3:40 pm and travels 210 km at 84 km/h. When does it arrive?”</p>
    <div class="versus">
      <div><p class="versus__h">Resumed from token IDs</p>
        <p class="answer-text"><span class="had">… divided by time</span>, so time equals distance divided by speed. The distance is 210 km, and the speed is 84 km/h. So time = 210 / 84. Let me do that division. …</p>
        <p class="versus__note">Keeps thinking, exactly like the uncut answer.</p></div>
      <div><p class="versus__h">Resumed from text</p>
        <p class="answer-text"><span class="had">… divided by time</span> <mark>&lt;/think&gt;</mark> To determine when the train arrives, we first calculate the time it takes to travel 210 km at a speed of 84 km/h. …</p>
        <p class="versus__note">The chat template closed the thinking block, so it answers early.</p></div>
    </div>
    <table class="sheet">
      <thead><tr><th scope="col">Same as the uncut answer</th><th scope="col">Cut while thinking</th><th scope="col">Cut in the answer</th></tr></thead>
      <tbody><tr><th scope="row">From token IDs</th><td><b>33</b> of 33</td><td><b>27</b> of 27</td></tr>
      <tr><th scope="row">From text</th><td><b>0</b> of 33</td><td><b>27</b> of 27</td></tr></tbody>
    </table>"""
    return plate("resume", "blue", "One answer, cut at token 75 and resumed two ways", body,
                 "Qwen3-1.7B on vLLM 0.35 with batch-invariant mode on. Ten prompts, each cut at six points.")


# --------------------------------------------------------------------------
# Unwrite: the product is the replay example in the case study; the counts are the two S1 runs on AWS
# (results/aws/runs.jsonl).
# --------------------------------------------------------------------------

def unwrite() -> str:
    body = """
    <table class="sheet sheet--undo">
      <thead><tr><th scope="col">What happened</th><th scope="col">revert-export</th><th scope="col">Unwrite</th></tr></thead>
      <tbody>
        <tr><th scope="row">A deploy sets the price to $0</th><td>$20 again</td><td>$20 again</td></tr>
        <tr><th scope="row">One is sold, so stock is 49</th><td><s>49</s> 50</td><td>49</td></tr>
        <tr><th scope="row">The shop edits the title</th><td><s>new title</s> old title</td><td>new title</td></tr>
        <tr><th scope="row">The customer’s order says $0</th><td>no warning</td><td>sent to a person</td></tr>
        <tr class="sheet__big"><th scope="row">Records left wrong with no warning, in two runs on AWS</th><td>861<br>723</td><td>0<br>0</td></tr>
      </tbody>
    </table>"""
    return plate("unwrite", "yellow", "One product, after each way of undoing the deploy", body,
                 "revert-export is the undo tool in AWS’s Bulk Executor. I reimplemented its method to run on the same data. Eight threads kept writing during each repair.")


# --------------------------------------------------------------------------
# UI Sentinel: one page under two reviews. phone.png is the sample page rendered at 2x; the boxes and the
# red overlay follow the two tools' own output for it (img/ui-sentinel/{verdict,pixels}.png). Counts are
# from the held-out pages in docs/research/eval-v2-heldout-results.md.
# --------------------------------------------------------------------------

TOP, HEIGHT = 180, 540  # the part of the 390px-wide page that is shown


def _boxes(items: list[tuple[int, int, int, int, str]]) -> str:
    """x0, y0, x1, y1 on the page."""
    return "".join(f'<span class="box box--{kind}" style="left:{x0 / 390:.2%};top:{(y0 - TOP) / HEIGHT:.2%};width:{(x1 - x0) / 390:.2%};height:{(y1 - y0) / HEIGHT:.2%}"></span>'
                   for x0, y0, x1, y1, kind in items)


def sentinel() -> str:
    def tally(name: str, found: int, alarms: int) -> str:
        return f"""<div><p class="tally__name">{name}</p>
          <p class="tally"><b>{found}</b> of 11 bugs found</p><p class="tally"><b>{alarms}</b> false alarms</p></div>"""

    mine = _boxes([(21, 442, 85, 482, "bug"), (94, 436, 224, 489, "want")])
    mine = mine.replace('box--bug" ', 'box--bug" data-tag="text truncated" ').replace('box--want" ', 'box--want" data-tag="style changed" ')
    pixel = _boxes([(39, 437, 369, 489, "bug"), (21, 499, 363, 671, "bug"), (21, 684, 324, 703, "bug")])
    body = f"""<div class="review">
      <div class="compare" style="--pos:60%">
        <img src="/img/ui-sentinel/phone.png" width="780" height="1080" loading="lazy" decoding="async" alt="A lamp’s product page on a phone. UI Sentinel boxes the price as truncated and the blue button as a style change. The pixel diff marks the whole price row, the description and the footer.">
        <div class="compare__a">{mine}</div>
        <div class="compare__b"><img src="/img/ui-sentinel/phone-pixels.png" width="780" height="1080" loading="lazy" decoding="async" alt="">{pixel}</div>
        <span class="compare__name compare__name--a" aria-hidden="true">UI Sentinel</span><span class="compare__name compare__name--b" aria-hidden="true">Pixel diff</span>
        <input class="compare__range" type="range" min="0" max="100" value="60" aria-label="Slide between the two reviews">
        <i class="compare__bar"></i>
      </div>
      <div class="tallies">{tally("UI Sentinel", 10, 22)}{tally("Pixel diff", 2, 302)}</div>
    </div>"""
    return plate("sentinel", "pink", "Asked for a blue “Buy now” button. On phones, the pull request also cut off the price.", body,
                 "Slide across the page to compare. It’s one of my test cases, redrawn larger from both tools’ output. The counts are from nine other pull requests, on pages the tool had not seen before.")


# --------------------------------------------------------------------------
# UI Sentinel as a service: README "Load test" (means of two rounds, except the first eight-thread run) and
# the docker kill test.
# --------------------------------------------------------------------------

RATES = [("8 threads, Python pixel loop", 20.9), ("8 processes, Python pixel loop", 33.8), ("8 threads, C++ pixel loop", 33.9)]
KILLED = [("0 s", "I kill the worker in the middle of a check"), ("30 s", "Its heartbeats have stopped, so it counts as dead"),
          ("then", "A sweep puts its job back in the queue"), ("52 s", "Another worker has finished the job")]


def service() -> str:
    bars = "".join(f'<div class="rate"><dt>{esc(n)}</dt><dd style="--w:{v / 33.9:.3f}"><b>{v}</b></dd></div>' for n, v in RATES)
    steps = "".join(f'<tr><td>{t}</td><td>{what}</td></tr>' for t, what in KILLED)
    body = f"""
    <dl class="rates">{bars}</dl>
    <div class="part"><p class="part__h">What happens to a check when its worker dies</p>
      <table class="sheet sheet--log"><tbody>{steps}</tbody></table></div>"""
    return plate("service", "yellow", "Checks a minute, on eight worker slots", body,
                 "A burst of 16 checks on one 32-core laptop, each at three screen sizes. The kill test runs in Docker.")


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
    return plate("kueue", "blue", "Three stuck jobs, and what the agent found at each step", states,
                 "Messages from real runs on a test cluster, shortened. Each row names the tool that read the object.",
                 switch("Why the job is stuck", [(k, t) for k, t, *_ in STUCK]))


SCREENS = [
    ("today", "Today", "/img/tcf/today-plan.jpg", (838, 784), "The Today page: the next lesson, a 30-minute session length, and a plan with a lesson, new words and a writing task.",
     "A new learner’s first day. Once there are mistakes and reviews, the plan is built from those."),
    ("path", "Path", "/img/tcf/path-units.jpg", (1004, 940), "The Path page: the next lesson, then the A1 units with their lessons and what each one teaches.",
     "Lessons open in order, and each unit says what you can do after it."),
    ("first", "First visit", "/img/tcf/first-visit.jpg", (800, 748), "The second of three setup questions: how much time per day, with an optional exam date.",
     "Three questions, then the first lesson. No account needed."),
]


def tcf() -> str:
    shots = "".join(f'<img data-state="{k}"{"" if i == 0 else " hidden"} src="{src}" width="{w}" height="{h}" loading="lazy" decoding="async" alt="{alt}">'
                    for i, (k, _, src, (w, h), alt, _) in enumerate(SCREENS))
    notes = "".join(f'<span data-state="{k}"{"" if i == 0 else " hidden"}>{note}</span>' for i, (k, *_, note) in enumerate(SCREENS))
    return plate("tcf", "pink", "Screens from the live app", f'<div class="screen">{shots}</div>', notes,
                 switch("Which screen", [(k, t) for k, t, *_ in SCREENS]))


FIGURES = {"llm-d": llmd, "resume-verify": resume, "unwrite": unwrite, "ui-sentinel": sentinel, "ui-sentinel-service": service,
           "kueue-toolset": kueue, "tcf-french-learning-platform": tcf}


# --------------------------------------------------------------------------
# What shows at the foot of each area on the home page: a piece of the work itself.
# --------------------------------------------------------------------------

def _art_infra() -> str:
    return '<pre class="art art--wire">' + "".join(_line(f'"{w}" <mark>[{t}]</mark>') for w, t in CHUNKS) + _line("curl: (18) transfer closed") + "</pre>"


def _art_product() -> str:
    return '<img class="art art--screen" src="/img/tcf/today-plan.jpg" width="838" height="784" decoding="async" alt="">'


def _art_backend() -> str:
    rows = [("price 20, stock 50", ""), ("price 0", "deploy v42"), ("stock 49", "customer order"), ("title edited", "shop"), ("order at $0", "sent to a person")]
    return '<div class="art art--log">' + "".join(f'<p{" class=undone" if who.startswith("deploy") else ""}><span>{what}</span><span>{who}</span></p>' for what, who in rows) + "</div>"


ART = {"ai-infra": _art_infra, "ai-product": _art_product, "backend": _art_backend}
