"""Interactive system diagrams.

A Flow is a set of nodes and edges drawn as inline SVG, plus an optional list of steps.
Without JavaScript it is a complete static diagram with a numbered list. With app.js:
hovering or focusing a node shows its details; Play walks the steps, highlighting the
nodes involved and drawing over each edge in turn (edges in one group move together,
groups move one after another). A node is a heavy rule with its text underneath, and sideways
edges run at the height of the rules, so a row reads as one line. Styling comes from the site's CSS variables.
"""

from __future__ import annotations

from html import escape as esc

W = 1040


class Flow:
    def __init__(self, key: str, title: str, desc: str, height: int, caption: str = "") -> None:
        self.key, self.title, self.desc, self.h, self.caption = key, title, desc, height, caption
        self.nodes: dict[str, dict] = {}
        self.edges: dict[str, dict] = {}
        self.steps: list[dict] = []

    # ---- model -------------------------------------------------------------

    def node(self, nid: str, x: float, y: float, title: str, lines: list[str], kind: str = "",
             w: float = 220, h: float = 92, detail: str = "") -> None:
        self.nodes[nid] = dict(x=x, y=y, w=w, h=h, title=title, lines=lines, kind=kind, detail=detail)

    def edge(self, eid: str, a: str, b: str, sides: tuple[str, str] | None = None,
             label: str | None = None, dashed: bool = False, via: list[tuple[float, float]] | None = None) -> None:
        self.edges[eid] = dict(a=a, b=b, sides=sides, label=label, dashed=dashed, via=via)

    def step(self, caption: str, nodes: str = "", edges: str = "", hot: str = "") -> None:
        """edges: groups separated by '|' play one after another; ids in a group play together.
        hot: nodes to mark as the point of interest (for example where a bug lives)."""
        self.steps.append(dict(caption=caption, nodes=nodes, edges=edges, hot=hot))

    # ---- geometry ----------------------------------------------------------

    def _anchor(self, n: dict, side: str) -> tuple[float, float]:
        """side is r, l, t or b. t and b take an offset along the rule, e.g. "b-50"."""
        x, y, w = n["x"], n["y"], n["w"]
        off = float(side[1:]) if len(side) > 1 else 0.0
        return {"r": (x + w, y), "l": (x, y), "t": (x + w / 2 + off, y - 2),
                "b": (x + w / 2 + off, y + 42 + 21 * len(n["lines"]))}[side[0]]

    def _auto_sides(self, a: dict, b: dict) -> tuple[str, str]:
        if b["x"] >= a["x"] + a["w"]:
            return "r", "l"
        if b["x"] + b["w"] <= a["x"]:
            return "l", "r"
        return ("b", "t") if b["y"] > a["y"] else ("t", "b")

    def _points(self, e: dict) -> list[tuple[float, float]]:
        a, b = self.nodes[e["a"]], self.nodes[e["b"]]
        sa, sb = e["sides"] or self._auto_sides(a, b)
        p0, p1 = self._anchor(a, sa), self._anchor(b, sb)
        if e["via"]:
            via = list(e["via"])   # written against the middle of a node's side; sideways ends move up to the rule
            if sa[0] in "rl":
                via[0] = (via[0][0], p0[1])
                if len(via) > 1 and abs(e["via"][1][1] - e["via"][0][1]) < 0.5:
                    via[1] = (via[1][0], p0[1])
            else:
                p0 = (via[0][0], p0[1])
            if sb[0] in "rl":
                via[-1] = (via[-1][0], p1[1])
            else:
                p1 = (via[-1][0], p1[1])
            return [p0, *via, p1]
        if abs(p0[1] - p1[1]) < 0.5 or abs(p0[0] - p1[0]) < 0.5:
            return [p0, p1]
        sa, sb = sa[0], sb[0]
        if sa in "rl" and sb in "rl":
            mx = (p0[0] + p1[0]) / 2
            return [p0, (mx, p0[1]), (mx, p1[1]), p1]
        if sa in "tb" and sb in "tb":
            my = (p0[1] + p1[1]) / 2
            return [p0, (p0[0], my), (p1[0], my), p1]
        if sa in "rl":
            return [p0, (p1[0], p0[1]), p1]
        return [p0, (p0[0], p1[1]), p1]

    @staticmethod
    def _path(points: list[tuple[float, float]], r: float = 4) -> str:
        """Orthogonal polyline with rounded corners."""
        if len(points) == 2:
            (x0, y0), (x1, y1) = points
            return f"M{x0:.1f} {y0:.1f} L{x1:.1f} {y1:.1f}"
        d = f"M{points[0][0]:.1f} {points[0][1]:.1f}"
        for i in range(1, len(points) - 1):
            (px, py), (cx, cy), (nx, ny) = points[i - 1], points[i], points[i + 1]
            l1 = max(abs(cx - px), abs(cy - py))
            l2 = max(abs(nx - cx), abs(ny - cy))
            rr = min(r, l1 / 2, l2 / 2)
            ux, uy = ((cx - px) / l1, (cy - py) / l1) if l1 else (0, 0)
            vx, vy = ((nx - cx) / l2, (ny - cy) / l2) if l2 else (0, 0)
            d += f" L{cx - ux * rr:.1f} {cy - uy * rr:.1f} Q{cx:.1f} {cy:.1f} {cx + vx * rr:.1f} {cy + vy * rr:.1f}"
        d += f" L{points[-1][0]:.1f} {points[-1][1]:.1f}"
        return d

    # ---- render ------------------------------------------------------------

    def _height(self) -> float:
        """Just tall enough for the lowest text or line."""
        ends = [n["y"] + 46 + 21 * len(n["lines"]) for n in self.nodes.values()]
        return max(ends + [y + 14 for e in self.edges.values() for _, y in e["via"] or []])

    def svg(self) -> str:
        k = self.key
        parts = [f'<defs><marker id="fl-arrow-{k}" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" markerWidth="9" markerHeight="9" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" class="fl-head"/></marker></defs>']
        for eid, e in self.edges.items():
            pts = self._points(e)
            cls = "fl-edge fl-edge--dash" if e["dashed"] else "fl-edge"
            parts.append(f'<path class="{cls}" data-edge="{eid}" data-a="{e["a"]}" data-b="{e["b"]}" d="{self._path(pts)}" marker-end="url(#fl-arrow-{k})"/>')
            if e["label"]:
                # Label the longest segment: centred above it if horizontal, beside it if vertical.
                segs = list(zip(pts, pts[1:]))
                (x0, y0), (x1, y1) = max(segs, key=lambda s: abs(s[1][0] - s[0][0]) + abs(s[1][1] - s[0][1]))
                if abs(y1 - y0) < 0.5:
                    parts.append(f'<text class="fl-elabel" x="{(x0 + x1) / 2:.0f}" y="{y0 - 8:.0f}" text-anchor="middle">{esc(e["label"])}</text>')
                else:
                    parts.append(f'<text class="fl-elabel" x="{x0 + 8:.0f}" y="{(y0 + y1) / 2 + 4:.0f}">{esc(e["label"])}</text>')
        for nid, n in self.nodes.items():
            cls = f"fl-node fl-node--{n['kind']}" if n["kind"] else "fl-node"
            aria = esc(n["title"] + ": " + " ".join(n["lines"]))
            inner = [f'<rect class="fl-hit" x="{n["x"]}" y="{n["y"] - 8}" width="{n["w"]}" height="{n["h"]}"/>',
                     f'<path class="fl-rule" d="M{n["x"]} {n["y"]} h{n["w"]}"/>',
                     f'<text class="fl-t" x="{n["x"]}" y="{n["y"] + 27}">{esc(n["title"])}</text>']
            for i, line in enumerate(n["lines"]):
                inner.append(f'<text class="fl-s" x="{n["x"]}" y="{n["y"] + 50 + i * 21}">{esc(line.replace(" · ", ", "))}</text>')
            focus = ' tabindex="0" role="button"' if n["detail"] else ""
            parts.append(f'<g class="{cls}" data-node="{nid}"{focus} aria-label="{aria}">{"".join(inner)}</g>')
        return (f'<svg class="fl-svg" viewBox="0 0 {W} {self._height():.0f}" role="group" aria-labelledby="fl-{k}-t">'
                f'<title id="fl-{k}-t">{esc(self.title)}</title>{"".join(parts)}</svg>')

    def html(self) -> str:
        details = "".join(f'<div class="flow__info" data-detail="{nid}" hidden><p class="label">{esc(n["title"])}</p><p>{n["detail"]}</p></div>'
                          for nid, n in self.nodes.items() if n["detail"])
        hint = "Hover or tap a part of the system for details." if details else ""
        steps = ""
        if self.steps:
            items = "".join(
                f'<li><button class="flow__step" type="button" data-nodes="{s["nodes"]}" data-edges="{s["edges"]}" data-hot="{s["hot"]}">'
                f'<span class="flow__n">{i}</span><span>{s["caption"]}</span></button></li>'
                for i, s in enumerate(self.steps, 1))
            steps = (f'<div class="flow__player"><div class="flow__controls"><button class="flow__play" type="button">'
                     f'<span class="flow__icon" aria-hidden="true"></span><span class="flow__playlabel">Play the flow</span></button>'
                     f'<span class="label">{len(self.steps)} steps</span></div><ol class="flow__steps">{items}</ol></div>')
        cap = f'<figcaption class="flow__caption">{self.caption}</figcaption>' if self.caption else ""
        default = f'<p class="flow__hint">{hint}</p>' if hint else ""
        return (f'<figure class="flow" data-flow aria-label="{esc(self.title)}"><div class="flow__canvas">{self.svg()}</div>'
                f'<div class="flow__detail" aria-live="polite">{default}{details}</div>{steps}{cap}</figure>')
