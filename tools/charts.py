"""Small bar charts in HTML. Bars grow in when scrolled into view; hovering a row shows its note.
Every value comes from a results file in the project's repo."""

from __future__ import annotations

from html import escape as esc

CHARTS: dict[str, str] = {}


def bars(key: str, title: str, unit: str, rows: list[dict], caption: str, max_value: float | None = None) -> None:
    top = max_value or max(r.get("hi", r["v"]) for r in rows)
    out = []
    for r in rows:
        v, hi = r["v"], r.get("hi")
        rng = f'<span class="bar__range" style="--a: {v / top:.4f}; --b: {hi / top:.4f}"></span>' if hi else ""
        cls = "bar bar--hl" if r.get("hl") else "bar"
        note = f'<span class="bar__note">{esc(r["note"])}</span>' if r.get("note") else ""
        out.append(f'<li class="{cls}" tabindex="0"><span class="bar__label">{esc(r["label"])}</span>'
                   f'<span class="bar__track"><span class="bar__fill" style="--v: {v / top:.4f}"></span>{rng}</span>'
                   f'<span class="bar__val">{esc(r["show"])}</span>{note}</li>')
    CHARTS[key] = (f'<figure class="chart" data-chart><p class="chart__title"><span>{esc(title)}</span><span class="label">{esc(unit)}</span></p>'
                   f'<ol class="bars">{"".join(out)}</ol><figcaption>{caption}</figcaption></figure>')


# UI Sentinel: held-out real pages, samples 011-019, before any fix (docs/research/eval-v2-heldout-results.md)
bars("us-recall", "Regressions caught, held-out real pages", "of 11", [
    {"label": "Pixel diff only", "v": 2, "show": "2", "note": "The classic visual-regression approach."},
    {"label": "Structure + geometry", "v": 10, "show": "10"},
    {"label": "Layered (UI Sentinel)", "v": 10, "show": "10", "hl": True, "note": "The one miss was a scoring blind spot: overflowing links lie outside their nav's box."},
], "Nine PRs on four Bootstrap example pages, labeled before the tool's output on them was read.", max_value=11)
bars("us-fp", "False findings, held-out real pages", "count", [
    {"label": "Pixel diff only", "v": 302, "show": "302", "note": "Every moved element shows up as a change."},
    {"label": "Structure + geometry", "v": 14, "show": "14"},
    {"label": "Layered (UI Sentinel)", "v": 22, "show": "22", "hl": True, "note": "Four classes of cause, each then fixed by a general rule."},
], "Clean PRs flagged: 3 of 4 for pixel diff, 2 of 4 for the layered method, before the fixes.")

# UI Sentinel: load test, 16-job burst, 32-core laptop (ADR 0004, runs/loadtest-layouts*)
bars("us-scale", "Throughput at 8 worker slots", "jobs / min", [
    {"label": "1 slot (reference)", "v": 4.7, "show": "4.7", "note": "Processing p50 12.7 s per job."},
    {"label": "8 threads, Python pixel diff", "v": 20.9, "show": "20.9", "note": "Per-job p50 stretched to 22.5 s: threads waited on the GIL."},
    {"label": "8 processes, Python pixel diff", "v": 33.8, "show": "33.8", "note": "Per-job p50 stayed at 13.6 s, which pointed at the interpreter."},
    {"label": "8 threads, C++ pixel diff", "v": 31.3, "hi": 36.5, "show": "31.3 – 36.5", "hl": True, "note": "Two rounds. Per-job p50 back to 12.6–14.5 s; threads now match processes."},
], "A burst of 16 full three-viewport checks. Same slots, threads vs. processes, before and after the C++ swap.", max_value=40)

# TCF French Learning Platform: vocabulary coverage on held-out quebec.ca texts (docs/content-quality.md)
bars("tcf-coverage", "B2 vocabulary coverage, held-out texts", "% of running words", [
    {"label": "Core list only", "v": 89.8, "show": "89.8%", "note": "31 quebec.ca documents (12,110 words) on topics absent from the main corpus."},
    {"label": "+ 365-word supplement", "v": 93.9, "show": "93.9%", "hl": True, "note": "Supplement size chosen by a split-half simulation that plateaued near 300 words."},
], "Not yet the 95% often cited for adequate comprehension. In-sample coverage is 97.1%, but that number is optimistic by design.", max_value=100)

# Unwrite: real AWS runs, S1 on the deployed stack (docs/evaluation.md, results/aws/runs.jsonl)
bars("uw-aws", "Items left silently wrong, on real AWS", "items per run", [
    {"label": "S1 bad deploy: AWS revert-export", "v": 723, "hi": 861, "show": "723 – 861", "note": "Writes inside the window, and later writes to the same items, are overwritten without a condition."},
    {"label": "S1 bad deploy: Unwrite", "v": 0, "show": "0", "hl": True, "note": "38 and 52 writes raced the repair; each was re-planned instead of overwritten."},
    {"label": "S2 uninstrumented script: revert-export", "v": 520, "hi": 560, "show": "520 – 560"},
    {"label": "S2 uninstrumented script: Unwrite", "v": 0, "show": "0", "hl": True, "note": "All 230 deletes attributed to the script's IAM role from CloudTrail; every legacy-service restock kept."},
    {"label": "S4 DynamoDB + S3 release: revert-export", "v": 490, "hi": 510, "show": "490 – 510"},
    {"label": "S4 DynamoDB + S3 release: Unwrite", "v": 0, "show": "0", "hl": True, "note": "29 and 35 objects restored by guarded copy; 37 and 40 races re-planned."},
], "Two seeds per method. 8 traffic threads keep writing while the repair runs through Step Functions.", max_value=900)

# Unwrite: concurrent-repair sweep, S1 (docs/evaluation.md, results/race)
bars("uw-race", "Silent errors as traffic races the repair", "items per run", [
    {"label": "No compare-and-set, 0 live writes", "v": 5.2, "show": "5.2", "note": "Live writes per repair write. Even with none, capture lag makes part of the plan stale."},
    {"label": "No compare-and-set, 2 live writes", "v": 8.6, "show": "8.6"},
    {"label": "No compare-and-set, 5 live writes", "v": 15.6, "show": "15.6", "note": "The same planner, writing unconditionally from a plan that is already stale."},
    {"label": "Unwrite, at every level", "v": 0, "show": "0", "hl": True, "note": "Failed conditions are re-planned from fresh history."},
], "S1, mean of 5 seeds, 90% of traffic on the affected items, capture lagging 50 operations. revert-export left 243–290 at the same levels.", max_value=16)
