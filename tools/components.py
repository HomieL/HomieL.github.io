"""Transcripts of real runs, for the case studies.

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
    return f'<pre data-state="{key}" tabindex="0"{attr}>' + "\n".join(out) + "</pre>"


RUNS = {
    "kueue": (SCENARIOS, "HolmesGPT on a test cluster, with the toolset. Shortened; every omission is marked."),
}


def transcripts(key: str) -> str:
    """Real terminal output, one run at a time."""
    runs, caption = RUNS[key]
    buttons = "".join(f'<button type="button" data-to="{k}" aria-pressed="{"true" if i == 0 else "false"}">{esc(label)}</button>' for i, (k, label, _) in enumerate(runs))
    pres = "".join(_pre(k, lines, i != 0) for i, (k, _, lines) in enumerate(runs))
    return (f'<figure class="run" data-fig="run"><div class="switch" role="group" aria-label="Which run">{buttons}</div>'
            f'{pres}<figcaption>{caption}</figcaption></figure>')
