"""Interactive components shared by the home page and case studies.

The Kueue transcripts are excerpts of real HolmesGPT runs on a kind cluster (kueue-doctor
cluster/results/*.log, first version of the toolset). Text is unchanged apart from omissions,
which are marked with an ellipsis.
"""

from __future__ import annotations

from html import escape as esc

SCENARIOS = [
    ("quota", "Quota exceeded", [
        ("cmd", "holmes ask \"Job 'gpu-train' in namespace 'ml-team' has been stuck in Pending for over 20 minutes. …\""),
        ("", ""),
        ("", "The Job gpu-train in namespace ml-team is stuck because insufficient GPU quota is available in the ClusterQueue."),
        ("", ""),
        ("dim", "Evidence from Workload job-gpu-train-7bf21:"),
        ("hot", "The QuotaReserved condition is False with this message:"),
        ("", "  couldn't assign flavors to pod set main: insufficient quota for example.com/fake-gpu in flavor default-flavor, … current podset request (3) > maximum capacity (2)"),
        ("", ""),
        ("", "Fix: 1 Reduce the Job's GPU request from 3 to 2 (or fewer)"),
        ("", "     2 Increase the ClusterQueue's GPU quota for the default-flavor to at least 3"),
        ("root", "ROOT_CAUSE: insufficient_quota"),
    ]),
    ("typo", "Queue name typo", [
        ("cmd", "holmes ask \"Job 'nightly-eval' in namespace 'ml-team' has been stuck in Pending for over 20 minutes. …\""),
        ("", ""),
        ("", "The Job 'nightly-eval' is stuck in Pending due to a queue misconfiguration."),
        ("", ""),
        ("", " • LocalQueue team-c-queue points to ClusterQueue gpu-cluster-qeue (typo: \"qeue\")"),
        ("", " • The actual ClusterQueue is named gpu-cluster-queue (correct spelling: \"queue\")"),
        ("hot", " • LocalQueue status shows: Active: False with reason ClusterQueueDoesNotExist"),
        ("", ""),
        ("dim", "Fix:"),
        ("", " kubectl patch localqueue team-c-queue -n ml-team --type='json' -p='[{\"op\": \"replace\", \"path\": \"/spec/clusterQueue\", \"value\": \"gpu-cluster-queue\"}]'"),
        ("root", "ROOT_CAUSE: queue_misconfigured"),
    ]),
    ("preempt", "Preempted", [
        ("cmd", "holmes ask \"Job 'lowpri-sweep' in namespace 'ml-team' was running but is now stuck in Pending again. …\""),
        ("", ""),
        ("", "The job lowpri-sweep in namespace ml-team was preempted by a higher-priority job and cannot be re-admitted due to insufficient quota."),
        ("", ""),
        ("", " 1 41s ago: lowpri-sweep was initially admitted and started running (priority: 100)"),
        ("", " 2 33s ago: Higher-priority job highpri-train (priority: 1000) arrived and needed resources"),
        ("", " 3 33s ago: Kueue preempted lowpri-sweep to make room for highpri-train"),
        ("", ""),
        ("hot", " • Evicted: True - \"Preempted to accommodate a workload (UID: 6979bbe6-…) due to prioritization in the ClusterQueue\""),
        ("", " • QuotaReserved: False - \"insufficient unused quota for example.com/fake-gpu in flavor default-flavor, 1 more needed\""),
        ("root", "ROOT_CAUSE: preempted_by_higher_priority"),
    ]),
]


def _pre(key: str, lines: list[tuple[str, str]], hidden: bool) -> str:
    out = []
    for kind, text in lines:
        if kind == "cmd":
            out.append(f'<span class="tl"><b class="ok">$</b> {esc(text)}</span>')
        elif kind == "dim":
            out.append(f'<span class="tl dim">{esc(text)}</span>')
        elif kind:
            out.append(f'<span class="tl"><b class="{kind}">{esc(text)}</b></span>')
        else:
            out.append(f'<span class="tl">{esc(text) or " "}</span>')
    attr = " hidden" if hidden else ""
    return f'<pre data-scn="{key}"{attr}>' + "\n".join(out) + "</pre>"


def terminal_switch(window, vt: str | None = None, compact: bool = False) -> str:
    """Scenario chips above a terminal window; app.js swaps the transcript and replays it."""
    chips = "".join(
        f'<button class="chip" type="button" data-scn="{k}" aria-pressed="{"true" if i == 0 else "false"}">{esc(label)}</button>'
        for i, (k, label, _) in enumerate(SCENARIOS))
    pres = "".join(_pre(k, lines, i != 0) for i, (k, _, lines) in enumerate(SCENARIOS))
    term = (f'<div class="term" data-type aria-live="polite" aria-label="Transcript of a real HolmesGPT run on a kind cluster">{pres}'
            f'<button class="replay" type="button">Replay</button></div>')
    style = f' style="view-transition-name: {vt}"' if vt else ""
    cls = "term-switch term-switch--compact" if compact else "term-switch"
    return (f'<div class="{cls}" data-term-switch><div class="chips" role="group" aria-label="Choose a real run">{chips}</div>'
            f'<div class="term-switch__win"{style}>{window(term, "zsh — kind-kueue-demo", "window--term")}</div></div>')


def compare() -> str:
    """Drag to compare UI Sentinel's verdict with a classic pixel diff of the same PR."""
    return """<div class="compare" style="--pos: 55%">
  <img class="compare__img" src="/img/ui-sentinel/pixels.png" width="390" height="720" alt="Classic pixel diff of the PR: the button, the description and the footer are all outlined in red." loading="eager">
  <div class="compare__over"><img class="compare__img" src="/img/ui-sentinel/verdict.png" width="390" height="720" alt="UI Sentinel's verdict on the same PR: the button outlined as an intended change, and the truncated price outlined as the one regression." loading="eager"></div>
  <span class="compare__tag compare__tag--l">UI Sentinel</span>
  <span class="compare__tag compare__tag--r">Pixel diff</span>
  <span class="compare__handle" aria-hidden="true"></span>
  <input class="compare__range" type="range" min="0" max="100" value="55" aria-label="Slide to compare UI Sentinel's verdict (left) with a classic pixel diff (right)">
</div>"""
