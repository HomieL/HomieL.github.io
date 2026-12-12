"""Architecture diagrams as inline SVG, styled by the site's CSS variables (light and dark)."""

from __future__ import annotations

from html import escape

W = 1000
COL = [0, 260, 520, 780]
CW = 220


class D:
    def __init__(self, key: str, height: int, title: str, desc: str) -> None:
        self.key, self.h, self.title, self.desc = key, height, title, desc
        self.parts: list[str] = []

    def box(self, x: float, y: float, title: str, lines: list[str], kind: str = "", w: float = CW, h: float = 110) -> None:
        cls = f"dg-box dg-box--{kind}" if kind else "dg-box"
        out = [f'<rect class="{cls}" x="{x + 1}" y="{y}" width="{w - 2}" height="{h}" rx="12"/>',
               f'<text class="dg-t" x="{x + 18}" y="{y + 32}">{escape(title)}</text>']
        for i, line in enumerate(lines):
            out.append(f'<text class="dg-s" x="{x + 18}" y="{y + 58 + i * 21}">{escape(line)}</text>')
        self.parts.append("".join(out))

    def label(self, x: float, y: float, text: str, anchor: str = "start") -> None:
        self.parts.append(f'<text class="dg-k" x="{x}" y="{y}" text-anchor="{anchor}">{escape(text.upper())}</text>')

    def arrow(self, points: list[tuple[float, float]], text: str | None = None, at: tuple[float, float] | None = None, dashed: bool = False) -> None:
        d = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in points)
        cls = "dg-a dg-a--dash" if dashed else "dg-a"
        self.parts.append(f'<path class="{cls}" d="{d}" marker-end="url(#arrow-{self.key})"/>')
        if text and at:
            self.parts.append(f'<text class="dg-l" x="{at[0]}" y="{at[1]}">{escape(text)}</text>')

    def svg(self) -> str:
        return (f'<svg class="dg" viewBox="0 0 {W} {self.h}" role="img" aria-labelledby="dg-{self.key}-t dg-{self.key}-d">'
                f'<title id="dg-{self.key}-t">{escape(self.title)}</title><desc id="dg-{self.key}-d">{escape(self.desc)}</desc>'
                f'<defs><marker id="arrow-{self.key}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
                f'<path d="M0 0 L10 5 L0 10 z" class="dg-head"/></marker></defs>' + "".join(self.parts) + "</svg>")


def tcf() -> str:
    d = D("tcf", 520, "TCF French Learning Platform architecture",
          "The browser calls 23 thin API routes, which call services. Services use a pure domain layer (planner, mastery, spaced repetition, the answer state machine) and Postgres, read official rules by exact key, and send model calls through a router to Claude Haiku for grading, Gemini Flash for practice generation, or a mock and answer-key fallback.")
    r1, r2, r3 = 20, 205, 390
    d.box(COL[0], r1, "Browser", ["Next.js + React UI", "guest or account session"])
    d.box(COL[1], r1, "API routes", ["23 thin handlers", "auth · errors · app_errors"])
    d.box(COL[2], r1, "Services", ["sessions · attempts", "generation · budget · runs"], "accent")
    d.box(COL[3], r1, "Postgres (Neon)", ["23 tables · 9 migrations", "learner model · reviews"])
    d.box(COL[1], r2, "LLM router", ["routes by purpose", "over budget → fallback"])
    d.box(COL[2], r2, "Domain (pure)", ["planner · Beta mastery · FSRS", "answer state machine"], "accent")
    d.box(COL[3], r2, "Official rules", ["5 records, exact-key lookup", "source URL + verified date"])
    d.box(COL[0], r3, "Mock / answer key", ["tests, and the fallback", "when the budget runs out"], "soft")
    d.box(COL[1], r3, "Claude Haiku", ["grading · writing rubric", "strict tools + Zod"], "soft")
    d.box(COL[2], r3, "Gemini Flash", ["practice generation", "learner text stripped"], "soft")
    y = r1 + 55
    d.arrow([(CW, y), (COL[1] - 4, y)])
    d.arrow([(COL[1] + CW, y), (COL[2] - 4, y)])
    d.arrow([(COL[2] + CW, y), (COL[3] - 4, y)])
    d.arrow([(COL[2] + CW / 2, r1 + 110), (COL[2] + CW / 2, r2 - 4)], "propose → validate → apply", (COL[2] + CW / 2 + 10, r1 + 152))
    d.arrow([(COL[2] + 30, r1 + 110), (COL[1] + CW - 30, r2 - 4)])
    d.arrow([(COL[2] + CW - 20, r1 + 110), (COL[3] + 40, r2 - 4)], "by key", (COL[3] + 52, r1 + 152))
    d.arrow([(COL[1] + CW / 2, r2 + 110), (COL[1] + CW / 2, r3 - 4)])
    d.arrow([(COL[1] + 30, r2 + 110), (COL[0] + CW - 40, r3 - 4)])
    d.arrow([(COL[1] + CW - 30, r2 + 110), (COL[2] + 40, r3 - 4)])
    return d.svg()


def kueue() -> str:
    d = D("kueue", 380, "How the Kueue toolset answers a question",
          "An engineer asks HolmesGPT why a job is pending. The agent follows the toolset's diagnostic order and calls a tool; the executor renders the script with shell-quoted parameters; the script validates each parameter before running kubectl get with read-only permissions; it walks from the job to its Workload, LocalQueue, ClusterQueue, cohort and admission checks; a jq summary of at most 50 items, or the exact command and error, goes back to the agent, which answers with the root cause and the condition it read.")
    r1, r2 = 20, 250
    d.box(COL[0], r1, "Engineer", ["“Why is gpu-train", "stuck Pending?”"])
    d.box(COL[1], r1, "HolmesGPT agent", ["follows the toolset's", "diagnostic order"], "accent")
    d.box(COL[2], r1, "Tool executor", ["expands env, renders", "params shell-quoted"])
    d.box(COL[3], r1, "Tool script", ["each param validated", "bad input → exit, no kubectl"], "accent")
    d.box(COL[3], r2, "kubectl get", ["read-only RBAC", "get and list only"], "soft")
    d.box(COL[2], r2, "Kueue objects", ["Job → Workload → queues", "cohort · admission checks"], "soft")
    d.box(COL[1], r2, "jq summary", ["≤ 50 items, or the", "exact command + error"])
    d.box(COL[0], r2, "Answer", ["root cause, citing the", "condition and numbers"], "accent")
    y = r1 + 55
    for a, b in ((0, 1), (1, 2), (2, 3)):
        d.arrow([(COL[a] + CW, y), (COL[b] - 4, y)])
    d.arrow([(COL[3] + CW / 2, r1 + 110), (COL[3] + CW / 2, r2 - 4)])
    y2 = r2 + 55
    d.arrow([(COL[3], y2), (COL[2] + CW + 4, y2)], "walks", (COL[2] + CW + 6, y2 - 14))
    d.arrow([(COL[2], y2), (COL[1] + CW + 4, y2)])
    d.arrow([(COL[1] + CW / 2, r2), (COL[1] + CW / 2, r1 + 114)])
    d.arrow([(COL[1] + 24, r1 + 110), (COL[0] + CW - 40, r2 - 4)])
    return d.svg()


def prep() -> str:
    d = D("prep", 400, "How a study chapter is generated",
          "A URL, pasted text or PDF goes to the Rust backend, which fetches and strips HTML or extracts PDF text. Three model calls run in parallel over the same text: concepts and architecture; trade-offs and comparisons; pitfalls and interview questions. They are joined into study notes. A quiz is generated from the notes as two parallel halves and read with a layered JSON parser; flashcards come from the same notes.")
    d.box(COL[0], 145, "Source", ["URL, pasted text", "or a PDF"])
    d.box(COL[1], 145, "Rust backend", ["fetch, HTML → text", "PDF text extraction"])
    parts = [("Part 1", "concepts · architecture"), ("Part 2", "trade-offs · comparisons"), ("Part 3", "pitfalls · interview Q&A")]
    for i, (t, s) in enumerate(parts):
        d.box(COL[2], 20 + i * 125, t, [s], "accent", h=90)
    d.box(COL[3], 20, "Study notes", ["three parts, joined"], h=90)
    d.box(COL[3], 145, "Quiz", ["two halves in parallel", "layered JSON parser"], h=110)
    d.box(COL[3], 290, "Flashcards", ["12 cards per chapter"], h=90)
    d.arrow([(CW, 200), (COL[1] - 4, 200)])
    for i in range(3):
        d.arrow([(COL[1] + CW, 200), (COL[2] - 4, 65 + i * 125)])
        d.arrow([(COL[2] + CW, 65 + i * 125), (COL[3] - 4, 65)])
    d.arrow([(COL[3] + CW / 2, 110), (COL[3] + CW / 2, 141)])
    d.arrow([(COL[3] + CW - 6, 110), (COL[3] + CW + 14, 130), (COL[3] + CW + 14, 335), (COL[3] + CW + 4, 335)])
    d.label(COL[2], 14 + 3 * 125 - 6, "fan-out: 3 calls in parallel")
    return d.svg()


def trace() -> str:
    d = D("trace", 330, "How trace.run builds a trace",
          "The Python solution is shown as text. A JavaScript mirror of the algorithm runs on your input; at each point where a Python line would run, a recorder saves a deep-copied snapshot with the line, phase, explanations, variables, call stack and visual state. A line finder looks each step's line up in the Python text and throws if they drift apart. The renderer shows code, variables, the call stack, an SVG visual and Bit's narration for the current step.")
    r1, r2 = 20, 205
    d.box(COL[0], r1, "Python solution", ["shown as text"])
    d.box(COL[1], r1, "JS mirror", ["same algorithm,", "runs on your input"], "accent")
    d.box(COL[2], r1, "Recorder", ["S(line, phase, desc, Bit)", "deep-copied snapshot"])
    d.box(COL[3], r1, "steps[ ]", ["781 with default inputs", "back = index − 1"])
    d.box(COL[0], r2, "lineFinder", ["finds each step's line", "throws if code drifts"], "accent")
    d.box(COL[3], r2, "Renderer", ["code · variables · stack", "SVG visual · Bit + voice"], "soft")
    y = r1 + 55
    for a, b in ((0, 1), (1, 2), (2, 3)):
        d.arrow([(COL[a] + CW, y), (COL[b] - 4, y)])
    d.arrow([(COL[0] + CW / 2, r1 + 110), (COL[0] + CW / 2, r2 - 4)], None, None, dashed=True)
    d.arrow([(COL[0] + CW, r2 + 55), (COL[2] + CW / 2, r2 + 55), (COL[2] + CW / 2, r1 + 114)], "line numbers", (COL[1] + 20, r2 + 45))
    d.arrow([(COL[3] + CW / 2, r1 + 110), (COL[3] + CW / 2, r2 - 4)])
    return d.svg()


def algo() -> str:
    d = D("algo", 390, "How AlgoQuest lessons and the playground work",
          "Lessons: lesson data is a list of cards; a registry maps each of eight card types to a renderer that returns the card and a check function; a correct answer earns XP, a wrong one costs a heart and re-queues the card once. Playground: your Python and a call go to a function finder, which marks recursive functions; an instrumenter adds a tracing decorator and keeps a line map; Brython runs it with a call cap; the result is a call tree with a hint for repeated calls.")
    d.label(0, 18, "Lessons")
    r1, r2 = 30, 245
    d.box(COL[0], r1, "Lesson data", ["7 lessons · 43 cards"])
    d.box(COL[1], r1, "Renderer registry", ["8 card types", "{ el, check() }"], "accent")
    d.box(COL[2], r1, "check()", ["answers computed by", "the algorithm itself"])
    d.box(COL[3], r1, "Progress", ["+XP, or −1 heart and", "the card comes back once"], "soft")
    d.label(0, r2 - 12, "Playground")
    d.box(COL[0], r2, "Your Python", ["and a call, e.g. fib(5)"])
    d.box(COL[1], r2, "findDefs", ["marks functions that", "call themselves"])
    d.box(COL[2], r2, "instrument", ["adds @__trace__, keeps", "a line map for errors"], "accent")
    d.box(COL[3], r2, "Brython → call tree", ["call cap 500 – 5,000", "repeated calls → memo hint"], "soft")
    for row in (r1, r2):
        for a, b in ((0, 1), (1, 2), (2, 3)):
            d.arrow([(COL[a] + CW, row + 55), (COL[b] - 4, row + 55)])
    return d.svg()


def us() -> str:
    d = D("us", 400, "UI Sentinel pipeline",
          "A pull request's intent, base and head go to the intent compiler, the only model call, which is cached and produces a checklist of Playwright assertions. Base and head are rendered at three viewports with noise controls. The structural diff compares DOM, accessibility tree and computed styles; geometry checks look for truncation, overlap, occlusion, overflow and accessibility violations; the pixel diff reports only regions that structure can't explain. The judge replays the checklist on base and head and labels each finding intended, regression, incomplete or weak check.")
    r1, r2 = 20, 250
    d.box(COL[0], r1, "Pull request", ["intent · base · head"])
    d.box(COL[1], r1, "Intent compiler", ["the only model call", "cached, schema-checked"], "accent")
    d.box(COL[2], r1, "Checklist", ["Playwright assertions", "replayed on base + head"])
    d.box(COL[3], r1, "Render", ["3 viewports, sandboxed", "noise controls on"])
    d.box(COL[3], r2, "L1 structure", ["DOM · accessibility tree", "computed styles"], "soft")
    d.box(COL[2], r2, "L3 geometry", ["truncation · overlap", "occlusion · axe-core"], "soft")
    d.box(COL[1], r2, "L2 pixels", ["only what structure", "can't explain (<90%)"], "soft")
    d.box(COL[0], r2, "Verdict", ["intended · regression", "incomplete · weak check"], "accent")
    y = r1 + 55
    for a, b in ((0, 1), (1, 2), (2, 3)):
        d.arrow([(COL[a] + CW, y), (COL[b] - 4, y)])
    d.arrow([(COL[3] + CW / 2, r1 + 110), (COL[3] + CW / 2, r2 - 4)])
    y2 = r2 + 55
    for a, b in ((3, 2), (2, 1), (1, 0)):
        d.arrow([(COL[a], y2), (COL[b] + CW + 4, y2)])
    d.arrow([(COL[2] + 30, r1 + 110), (COL[0] + CW - 30, r2 - 4)], None, None, dashed=True)
    return d.svg()


DIAGRAMS = {"us": us(), "tcf": tcf(), "kueue": kueue(), "prep": prep(), "trace": trace(), "algo": algo()}
