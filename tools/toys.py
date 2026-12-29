"""The playable demos on the home page. Markup only; toys.js runs them.

Each one is a small model of a bug the project deals with, and says so in its note.
Measured numbers sit next to the toy, never inside it. Without JavaScript the toys
show their first state as plain text.
"""

from __future__ import annotations

from html import escape as esc


def toy(key: str, title: str, inner: str, note: str) -> str:
    return (f'<div class="toy" data-toy="{key}"><h3 class="toy__title">{title}</h3>{inner}'
            f'<p class="toy__note">{note}</p></div>')


def stream() -> str:
    inner = """
<p class="say say--me">Is 221 prime?</p>
<div class="say say--ai">
  <div class="think"><span class="think__tag">thinking</span><p class="think__text">221 is odd. The digits add up to 5, so 3 is out. It doesn’t end in 0 or 5. 7 × 31 is 217, no. 11 × 20 is 220, no. 13 × 17 is 221. Got it.</p></div>
  <p class="answer">No. 221 = 13 × 17.</p>
</div>
<div class="toy__bar">
  <span class="http"><i></i>HTTP 200</span>
  <span class="toy__keys">
    <button class="push push--red" type="button" data-do="cut">Cut the connection</button>
    <button class="push" type="button" data-do="text" hidden>Resume from text</button>
    <button class="push" type="button" data-do="ids" hidden>Resume from token IDs</button>
    <button class="push push--quiet" type="button" data-do="again" hidden>Again</button>
  </span>
</div>
<p class="verdict" role="status">Cut it before it gets to 13.</p>"""
    note = ('The conversation is scripted. The bug is real: on vLLM, answers cut off mid-thought and resumed from text '
            'matched an uninterrupted run <strong>0 times out of 33</strong>. From token IDs, <strong>33 out of 33</strong>. '
            '<a href="https://github.com/durable-inference/resume-verify#results">See the runs</a>')
    return toy("stream", "A model is thinking. Interrupt it.", inner, note)


def load() -> str:
    dots = "<i></i>" * 100
    inner = f"""
<div class="dots" aria-hidden="true">{dots}</div>
<p class="keys-row"><span><i class="d d--ok"></i>on time</span><span><i class="d d--late"></i>waited too long</span><span><i class="d d--no"></i>turned away</span></p>
<label class="slide"><span>Load <b data-out="load">3×</b></span><input id="toy-load" type="range" min="1" max="20" step="0.5" value="3"></label>
<div class="read">
  <p><span>The metric says</span><b data-out="pct">67% on time</b></p>
  <label class="switch"><input id="toy-fix" type="checkbox"><i></i><span>Count the rejections (my fix)</span></label>
</div>
<p class="verdict" role="status" data-out="say">Push the load up and watch the number improve.</p>"""
    note = ('A toy model of 100 requests, with room for 1× load. In the pull request’s own simulation the old check read '
            '<strong>95% on time at 20× load</strong>. <a href="https://github.com/llm-d/llm-d-autoscaling/pull/1717">Pull request #1717</a>')
    return toy("load", "Overload the server", inner, note)


ITEMS = [("Desk lamp", 48, 12), ("Mug", 14, 40), ("Chair", 120, 9), ("Notebook", 9, 75)]


def shop() -> str:
    rows = "".join(f'<tr><th scope="row">{esc(n)}</th><td data-c="price">${p}</td><td data-c="stock">{s}</td><td data-c="flag"></td></tr>'
                   for n, p, s in ITEMS)
    inner = f"""
<table class="shop"><thead><tr><th scope="col">Item</th><th scope="col">Price</th><th scope="col">Stock</th><th scope="col"><span class="sr">Notes</span></th></tr></thead><tbody>{rows}</tbody></table>
<div class="toy__bar">
  <span class="orders"><b data-out="orders">0</b> orders since the deploy</span>
  <span class="toy__keys">
    <button class="push push--red" type="button" data-do="deploy">Ship the bad deploy</button>
    <button class="push" type="button" data-do="restore" hidden>Restore the backup</button>
    <button class="push" type="button" data-do="unwrite" hidden>Unwrite it</button>
    <button class="push push--quiet" type="button" data-do="again" hidden>Again</button>
  </span>
</div>
<p class="verdict" role="status">The shop is open and people are buying.</p>"""
    note = 'Four rows instead of thousands. The numbers next to this come from the real thing, on AWS, with traffic running.'
    return toy("shop", "Break the prices, then fix them", inner, note)


def spot() -> str:
    inner = """
<p class="ask">An AI agent was asked to <b>make “Buy now” blue</b>. What else did it change?</p>
<div class="pair">
  <figure><img src="/img/ui-sentinel/base.png" width="390" height="720" alt="Product page before the change: price $1,299.99, a red Buy now button, and Add to wishlist on its own row." loading="lazy"><figcaption>Before</figcaption></figure>
  <figure><div class="after"><img data-after src="/img/ui-sentinel/head.png" width="390" height="720" alt="Product page after the change: the Buy now button is blue, Add to wishlist sits beside it, and the price is cut off to a dollar sign and dots." loading="lazy">
    <button type="button" class="spot__hit" data-hit="price" style="left:4%;top:60%;width:17%;height:9%" aria-label="The price"></button>
    <button type="button" class="spot__hit" data-hit="buy" style="left:24%;top:60%;width:33%;height:9%" aria-label="The Buy now button"></button>
    <button type="button" class="spot__hit" data-hit="wish" style="left:60%;top:60%;width:35%;height:9%" aria-label="The Add to wishlist button"></button>
    <button type="button" class="spot__hit" data-hit="text" style="left:4%;top:70%;width:92%;height:16%" aria-label="The description"></button>
    <button type="button" class="spot__hit" data-hit="none" style="left:4%;top:2%;width:92%;height:57%" aria-label="The header, photo and title"></button>
  </div><figcaption>After. Click what’s broken.</figcaption></figure>
</div>
<div class="toy__bar">
  <span class="toy__keys">
    <button class="push push--quiet" type="button" data-do="show">Just show me</button>
    <button class="push" type="button" data-do="pixels" hidden>What a pixel diff reports</button>
    <button class="push push--quiet" type="button" data-do="again" hidden>Again</button>
  </span>
</div>
<p class="verdict" role="status">One thing on the right is broken.</p>"""
    note = 'Both marked-up versions are real output for this page.'
    return toy("spot", "Find what it broke", inner, note)


JOBS = [
    ("gpu-train", "Not enough quota. It asks for 3 GPUs and the queue’s maximum is 2.", "current podset request (3) > maximum capacity (2)"),
    ("nightly-eval", "A typo. Its queue points to gpu-cluster-qeue, which doesn’t exist.", "Active: False, reason ClusterQueueDoesNotExist"),
    ("lowpri-sweep", "It was running until highpri-train arrived with priority 1000.", "Preempted to accommodate a workload"),
]


def jobs() -> str:
    rows = "".join(f"""<li><div class="job"><code>{esc(n)}</code><span class="pend">Pending</span>
<button class="push push--small" type="button" aria-expanded="false">Ask why</button></div>
<div class="why" hidden><p>{esc(w)}</p><code>{esc(e)}</code></div></li>""" for n, w, e in JOBS)
    inner = f'<ul class="jobs">{rows}</ul>'
    note = 'Answers shortened from real HolmesGPT runs on a test cluster.'
    return toy("jobs", "Three stuck jobs, one unhelpful word", inner, note)
