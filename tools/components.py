"""Interactive components shared by the home page and case studies.

The Kueue transcripts are excerpts of real HolmesGPT runs on a kind cluster (kueue-doctor
cluster/results/*.log, first version of the toolset). Text is unchanged apart from omissions,
which are marked with an ellipsis.

The Unwrite transcripts are real runs of the project's simulation (`eval.run`, seed 0, Dec 2026);
the simulation is deterministic, and these lines match results/main in the repo. Blank lines
between runs are added for readability.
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


UW_CMD = "uv run python -m eval.run --seeds 1 --scenarios {s} --methods pitr,revert-export,unwrite"

UNWRITE_RUNS = [
    ("s1", "S1 Bad deploy", [
        ("cmd", UW_CMD.format(s="S1")),
        ("", ""),
        ("", "S1 seed=0 pitr             wrong= 308 silent= 308 (bad 0, lost 222, derived 86) escalated=  0 writes= 282 8.9s"),
        ("", ""),
        ("", "S1 seed=0 revert-export    wrong= 235 silent= 235 (bad 0, lost 150, derived 85) escalated=  0 writes= 191 8.5s"),
        ("", ""),
        ("hot", "S1 seed=0 unwrite          wrong=  67 silent=   0 (bad 0, lost 0, derived 0) escalated= 74 writes=  28 19.2s"),
    ]),
    ("s2", "S2 Wrong-tenant script", [
        ("cmd", UW_CMD.format(s="S2")),
        ("", ""),
        ("", "S2 seed=0 pitr             wrong= 357 silent= 357 (bad 0, lost 357, derived 0) escalated=  0 writes= 431 9.3s"),
        ("", ""),
        ("", "S2 seed=0 revert-export    wrong= 262 silent= 262 (bad 0, lost 262, derived 0) escalated=  0 writes= 337 9.2s"),
        ("", ""),
        ("hot", "S2 seed=0 unwrite          wrong=   0 silent=   0 (bad 0, lost 0, derived 0) escalated=  0 writes=  74 14.7s"),
    ]),
    ("s3", "S3 Bad migration", [
        ("cmd", UW_CMD.format(s="S3")),
        ("", ""),
        ("", "S3 seed=0 pitr             wrong= 276 silent= 276 (bad 0, lost 257, derived 19) escalated=  0 writes= 271 8.6s"),
        ("", ""),
        ("", "S3 seed=0 revert-export    wrong= 194 silent= 194 (bad 0, lost 171, derived 23) escalated=  0 writes= 183 8.4s"),
        ("", ""),
        ("hot", "S3 seed=0 unwrite          wrong=  28 silent=   0 (bad 0, lost 0, derived 0) escalated=151 writes=  54 26.3s"),
    ]),
    ("s4", "S4 DynamoDB + S3 release", [
        ("cmd", UW_CMD.format(s="S4")),
        ("", ""),
        ("", "S4 seed=0 pitr             wrong= 295 silent= 295 (bad 3, lost 238, derived 54) escalated=  0 writes= 301 24.7s"),
        ("", ""),
        ("", "S4 seed=0 revert-export    wrong= 218 silent= 218 (bad 3, lost 156, derived 59) escalated=  0 writes= 198 23.6s"),
        ("", ""),
        ("hot", "S4 seed=0 unwrite          wrong=  47 silent=   0 (bad 0, lost 0, derived 0) escalated= 52 writes=  36 30.7s"),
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


# Real output of the command, 2026-12-24, columns aligned.
LLMD_PRS = [
    ("prs", "Pull requests", [
        ("cmd", "gh search prs --author YichenZhou113 --owner llm-d"),
        ("", ""),
        ("hot", "llm-d-inference-sim  #1040  merged  Support return_token_ids on chat and text completions"),
        ("hot", "llm-d-inference-sim  #1094  merged  Use kv_transfer_params.prompt_token_ids as the chat prompt"),
        ("hot", "llm-d-inference-sim  #1108  merged  Add mid-stream fault injection for streamed responses"),
        ("", "llm-d-autoscaling    #1717  open    scaling advisor: gate the knee's low verdict on the"),
        ("", "                                     Flow Control queue too"),
        ("", "llm-d-benchmark      #2364  open    Measure idle accelerator-minutes and pod overshoot of a run"),
    ]),
]

TERMINALS = {
    "kueue": (SCENARIOS, "zsh — kind-kueue-demo", "Transcript of a real HolmesGPT run on a kind cluster"),
    "unwrite": (UNWRITE_RUNS, "zsh — unwrite", "Transcript of a real run of the Unwrite simulation"),
    "llmd": (LLMD_PRS, "zsh — llm-d", "The author's pull requests to the llm-d organization", "GitHub, Dec 24"),
}


def terminal_switch(window, key: str = "kueue") -> str:
    """Scenario tabs above a terminal window; app.js swaps the transcript and replays it."""
    scenarios, url, aria, *rest = TERMINALS[key]
    seg_label = rest[0] if rest else "Real runs"
    tabs = "".join(
        f'<button class="seg__btn" type="button" data-scn="{k}" aria-pressed="{"true" if i == 0 else "false"}">{esc(label)}</button>'
        for i, (k, label, _) in enumerate(scenarios))
    pres = "".join(_pre(k, lines, i != 0) for i, (k, _, lines) in enumerate(scenarios))
    term = (f'<div class="term" data-type aria-live="polite" aria-label="{esc(aria)}">{pres}'
            f'<button class="replay" type="button">Replay</button></div>')
    return (f'<div class="term-switch" data-term-switch><div class="seg" role="group" aria-label="Choose a real run">'
            f'<span class="label">{esc(seg_label)}</span>{tabs}</div>{window(term, url, "window--term")}</div>')


def compare() -> str:
    """Drag to compare UI Sentinel's verdict with a classic pixel diff of the same PR."""
    return """<p class="compare-legend" aria-hidden="true"><span class="label">← UI Sentinel</span><span class="label">Pixel diff →</span></p>
<div class="compare" style="--pos: 55%">
  <img class="compare__img" src="/img/ui-sentinel/pixels.png" width="390" height="720" alt="Classic pixel diff of the PR: the button, the description and the footer are all outlined in red." loading="eager">
  <div class="compare__over"><img class="compare__img" src="/img/ui-sentinel/verdict.png" width="390" height="720" alt="UI Sentinel's verdict on the same PR: the button outlined as an intended change, and the truncated price outlined as the one regression." loading="eager"></div>
  <span class="compare__handle" aria-hidden="true"></span>
  <input class="compare__range" type="range" min="0" max="100" value="55" aria-label="Slide to compare UI Sentinel's verdict (left) with a classic pixel diff (right)">
</div>"""
