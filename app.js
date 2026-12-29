// Portfolio interactions. No framework; every feature degrades to readable static HTML.
(function () {
  "use strict";

  var root = document.documentElement;
  root.classList.add("js");
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  var darkQuery = window.matchMedia("(prefers-color-scheme: dark)");
  var SVG = "http://www.w3.org/2000/svg";

  function svgEl(name, attrs) {
    var el = document.createElementNS(SVG, name);
    for (var k in attrs) el.setAttribute(k, attrs[k]);
    return el;
  }

  // ---------- theme ----------
  var themeButton = document.querySelector(".theme");
  function currentTheme() { return root.dataset.theme || (darkQuery.matches ? "dark" : "light"); }
  function renderThemeButton() {
    var next = currentTheme() === "dark" ? "light" : "dark";
    themeButton.querySelector(".theme__label").textContent = next === "dark" ? "Dark" : "Light";
    themeButton.setAttribute("aria-label", "Switch to " + next + " theme");
  }
  themeButton.addEventListener("click", function () {
    var next = currentTheme() === "dark" ? "light" : "dark";
    root.dataset.theme = next;
    localStorage.setItem("theme", next);
    renderThemeButton();
  });
  darkQuery.addEventListener("change", renderThemeButton);
  renderThemeButton();

  // ---------- nav ----------
  var nav = document.querySelector(".nav");
  var bands = Array.prototype.slice.call(document.querySelectorAll(".band"));
  var home = nav.className;
  // The bar takes the color of whatever is under it, so it never cuts across a band.
  function onScroll() {
    var under = bands.filter(function (b) { var r = b.getBoundingClientRect(); return r.top <= 64 && r.bottom > 40; }).pop();
    var color = under && (under.className.match(/c-\w+/) || document.body.className.match(/c-\w+/));
    nav.className = home + (color ? " " + color[0] : " is-plain");
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  // ---------- case study table of contents: highlight the section in view ----------
  var tocLinks = Array.prototype.slice.call(document.querySelectorAll(".toc a"));
  if (tocLinks.length && "IntersectionObserver" in window) {
    var byId = {};
    tocLinks.forEach(function (a) { byId[a.getAttribute("href").slice(1)] = a; });
    var visible = {};
    var spy = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { visible[e.target.id] = e.isIntersecting; });
      var current = null;
      document.querySelectorAll(".cs-section").forEach(function (s) { if (!current && visible[s.id]) current = s.id; });
      if (!current) return;
      tocLinks.forEach(function (a) {
        var on = a === byId[current];
        a.classList.toggle("is-current", on);
        if (on) a.setAttribute("aria-current", "location"); else a.removeAttribute("aria-current");
      });
    }, { rootMargin: "-20% 0px -60% 0px" });
    document.querySelectorAll(".cs-section").forEach(function (s) { spy.observe(s); });
  }

  // ---------- terminal: lines arrive one by one when it scrolls into view ----------
  document.querySelectorAll("[data-type]").forEach(function (term) {
    var timer = null;
    function play() {
      var pre = term.querySelector("pre:not([hidden])") || term;
      var lines = Array.prototype.slice.call(pre.querySelectorAll(".tl"));
      clearInterval(timer);
      if (reduceMotion.matches) return;
      term.classList.add("is-typing");
      lines.forEach(function (l) { l.classList.remove("is-shown"); });
      var i = 0;
      timer = setInterval(function () {
        if (i >= lines.length) { clearInterval(timer); term.classList.remove("is-typing"); return; }
        lines[i++].classList.add("is-shown");
      }, 120);
    }
    term.play = play;
    var replay = term.querySelector(".replay");
    if (replay) replay.addEventListener("click", play);
    if ("IntersectionObserver" in window) {
      var seen = new IntersectionObserver(function (entries) {
        if (entries[0].isIntersecting) { play(); seen.disconnect(); }
      }, { threshold: 0.45 });
      seen.observe(term);
    }
  });

  // Scenario tabs above a terminal: swap the transcript and replay it.
  document.querySelectorAll("[data-term-switch]").forEach(function (sw) {
    var term = sw.querySelector("[data-type]");
    var tabs = Array.prototype.slice.call(sw.querySelectorAll(".seg__btn"));
    tabs.forEach(function (tab) {
      tab.addEventListener("click", function () {
        tabs.forEach(function (t) { t.setAttribute("aria-pressed", t === tab ? "true" : "false"); });
        term.querySelectorAll("pre").forEach(function (p) { p.hidden = p.dataset.scn !== tab.dataset.scn; });
        if (term.play) term.play();
      });
    });
  });

  // ---------- compare: follows the mouse; drag or keyboard on touch and for screen readers ----------
  var finePointer = window.matchMedia("(hover: hover) and (pointer: fine)");
  document.querySelectorAll(".compare").forEach(function (box) {
    var range = box.querySelector(".compare__range");
    function set(v) { range.value = v; box.style.setProperty("--pos", v + "%"); }
    function fromEvent(e) {
      var r = box.getBoundingClientRect();
      set(Math.max(0, Math.min(100, ((e.clientX - r.left) / r.width) * 100)));
    }
    range.addEventListener("input", function () { box.style.setProperty("--pos", range.value + "%"); });
    box.addEventListener("pointermove", function (e) {
      if (finePointer.matches || box.hasPointerCapture(e.pointerId)) fromEvent(e);
    });
    box.addEventListener("pointerdown", function (e) { box.setPointerCapture(e.pointerId); fromEvent(e); });
  });

  // ---------- interactive system diagrams ----------
  function wait(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }
  function ease(t) { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }

  document.querySelectorAll("[data-flow]").forEach(function (fig) {
    var svg = fig.querySelector("svg");
    var nodes = Array.prototype.slice.call(fig.querySelectorAll(".fl-node"));
    var edges = Array.prototype.slice.call(fig.querySelectorAll(".fl-edge"));
    var infos = Array.prototype.slice.call(fig.querySelectorAll(".flow__info"));
    var hint = fig.querySelector(".flow__hint");
    var stepButtons = Array.prototype.slice.call(fig.querySelectorAll(".flow__step"));
    var playButton = fig.querySelector(".flow__play");
    var playLabel = fig.querySelector(".flow__playlabel");
    var run = 0;          // bumping this cancels any running animation
    var played = false;

    function edge(id) { return fig.querySelector('.fl-edge[data-edge="' + id + '"]'); }
    function node(id) { return fig.querySelector('.fl-node[data-node="' + id + '"]'); }

    // Hover or focus a node: show its details and light up its connections.
    function showDetail(id) {
      var found = false;
      infos.forEach(function (d) { var on = d.dataset.detail === id; d.hidden = !on; found = found || on; });
      if (hint) hint.hidden = found;
    }
    nodes.forEach(function (n) {
      var id = n.dataset.node;
      function on() {
        n.classList.add("is-hover");
        edges.forEach(function (e) { e.classList.toggle("is-near", e.dataset.a === id || e.dataset.b === id); });
        showDetail(id);
      }
      function off() {
        n.classList.remove("is-hover");
        edges.forEach(function (e) { e.classList.remove("is-near"); });
      }
      n.addEventListener("mouseenter", on);
      n.addEventListener("mouseleave", off);
      n.addEventListener("focus", on);
      n.addEventListener("blur", off);
      n.addEventListener("click", on);
      n.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); on(); } });
    });

    // A packet travels along one edge.
    function travel(path, token) {
      return new Promise(function (resolve) {
        if (!path || reduceMotion.matches) return resolve();
        var len = path.getTotalLength();
        var dot = svgEl("circle", { r: 6, class: "fl-packet" });
        svg.appendChild(dot);
        var start = null;
        var dur = Math.max(450, Math.min(1100, len * 2.2));
        function frame(t) {
          if (token !== run) { dot.remove(); return resolve(); }
          if (start === null) start = t;
          var k = Math.min(1, (t - start) / dur);
          var p = path.getPointAtLength(len * ease(k));
          dot.setAttribute("cx", p.x); dot.setAttribute("cy", p.y);
          if (k < 1) requestAnimationFrame(frame); else { dot.remove(); resolve(); }
        }
        requestAnimationFrame(frame);
      });
    }

    function clear() {
      fig.classList.remove("is-active");
      nodes.forEach(function (n) { n.classList.remove("is-on", "is-hot"); });
      edges.forEach(function (e) { e.classList.remove("is-on"); });
      stepButtons.forEach(function (b) { b.classList.remove("is-current"); b.removeAttribute("aria-current"); });
    }

    // Light up one step; edge groups ("a b|c") animate one after another.
    function activate(i, token) {
      var b = stepButtons[i];
      clear();
      fig.classList.add("is-active");
      b.classList.add("is-current");
      b.setAttribute("aria-current", "step");
      (b.dataset.nodes || "").split(" ").filter(Boolean).forEach(function (id) { var n = node(id); if (n) n.classList.add("is-on"); });
      (b.dataset.hot || "").split(" ").filter(Boolean).forEach(function (id) { var n = node(id); if (n) n.classList.add("is-on", "is-hot"); });
      var groups = (b.dataset.edges || "").split("|").map(function (g) { return g.split(" ").filter(Boolean); }).filter(function (g) { return g.length; });
      groups.forEach(function (g) { g.forEach(function (id) { var e = edge(id); if (e) e.classList.add("is-on"); }); });
      return groups.reduce(function (p, g) {
        return p.then(function () { return Promise.all(g.map(function (id) { return travel(edge(id), token); })); });
      }, Promise.resolve());
    }

    function setPlaying(on, label) {
      fig.classList.toggle("is-playing", on);
      if (playLabel) playLabel.textContent = label;
    }

    function play() {
      var token = ++run;
      played = true;
      setPlaying(true, "Pause");
      var chain = Promise.resolve();
      stepButtons.forEach(function (_, i) {
        chain = chain.then(function () {
          if (token !== run) return;
          return activate(i, token).then(function () { return token === run ? wait(reduceMotion.matches ? 2200 : 1300) : null; });
        });
      });
      chain.then(function () { if (token === run) setPlaying(false, "Replay"); });
    }

    if (playButton) {
      playButton.addEventListener("click", function () {
        if (fig.classList.contains("is-playing")) { run++; setPlaying(false, "Play the flow"); }
        else play();
      });
    }
    stepButtons.forEach(function (b, i) {
      b.addEventListener("click", function () {
        var token = ++run;
        played = true;
        setPlaying(false, "Play the flow");
        activate(i, token);
      });
    });

    // Play once, the first time a flow with steps scrolls well into view.
    if (stepButtons.length && "IntersectionObserver" in window && !reduceMotion.matches) {
      var seen = new IntersectionObserver(function (entries) {
        if (entries[0].isIntersecting && !played) { play(); seen.disconnect(); }
      }, { threshold: 0.6 });
      seen.observe(fig.querySelector(".flow__canvas"));
    }
  });

  // ---------- charts: bars grow in when scrolled into view ----------
  document.querySelectorAll("[data-chart]").forEach(function (chart) {
    if (!("IntersectionObserver" in window)) { chart.classList.add("is-visible"); return; }
    var io = new IntersectionObserver(function (entries) {
      if (entries[0].isIntersecting) { chart.classList.add("is-visible"); io.disconnect(); }
    }, { threshold: 0.4 });
    io.observe(chart);
  });

  // ---------- soft glow that follows the pointer on panels ----------
  if (finePointer.matches && !reduceMotion.matches) {
    document.querySelectorAll("[data-glow]").forEach(function (el) {
      el.addEventListener("pointermove", function (e) {
        var r = el.getBoundingClientRect();
        el.style.setProperty("--mx", (e.clientX - r.left) + "px");
        el.style.setProperty("--my", (e.clientY - r.top) + "px");
      });
    });
  }

  // ---------- path (About) ----------
  var path = document.querySelector("[data-path]");
  function drawPath() {
    if (!path) return;
    var svg = path.querySelector(".path__line");
    svg.innerHTML = "";
    if (window.innerWidth <= 760) return;
    var box = path.getBoundingClientRect();
    var items = Array.prototype.slice.call(path.querySelectorAll(".path__list li"));
    var odd = items.filter(function (_, i) { return i % 2 === 0; });
    var even = items.filter(function (_, i) { return i % 2 === 1; });
    var top = Math.max.apply(null, odd.map(function (li) { return li.getBoundingClientRect().bottom; })) - box.top;
    var bottom = Math.min.apply(null, even.map(function (li) { return li.getBoundingClientRect().top; })) - box.top;
    var mid = (top + bottom) / 2;
    var amp = (bottom - top) / 2 - 22;
    var x0 = 24, x1 = box.width - 24;
    function y(x) {
      var u = (x - x0) / (x1 - x0);
      return mid + amp * (0.55 - 0.7 * u) * 0.9 + amp * 0.35 * Math.sin(u * Math.PI * 3);
    }
    svg.setAttribute("viewBox", "0 0 " + box.width + " " + box.height);
    var xs = items.map(function (li) { var r = li.getBoundingClientRect(); return r.left + r.width / 2 - box.left; });
    var split = (xs[5] + xs[6]) / 2;
    function trail(from, to, cls) {
      var d = "";
      for (var x = from; x <= to; x += 4) d += (d ? " L" : "M") + x.toFixed(1) + " " + y(x).toFixed(1);
      svg.appendChild(svgEl("path", { d: d, class: "trail " + cls }));
    }
    trail(x0, split, "trail--design");
    trail(split, x1, "trail--eng");
    items.forEach(function (li, i) {
      var r = li.getBoundingClientRect();
      var cy = y(xs[i]);
      var up = i % 2 === 0;
      var end = up ? r.bottom - box.top - 12 : r.top - box.top + 12;
      svg.appendChild(svgEl("line", { x1: xs[i], y1: up ? cy - 10 : cy + 10, x2: xs[i], y2: end, class: "tick" }));
      var node = svgEl("circle", { cx: xs[i], cy: cy, r: 6, class: "node" + (li.dataset.phase === "next" ? " node--next" : "") });
      svg.appendChild(node);
      li.onmouseenter = function () { node.classList.add("is-active"); };
      li.onmouseleave = function () { node.classList.remove("is-active"); };
    });
  }
  var raf = null;
  function redraw() { cancelAnimationFrame(raf); raf = requestAnimationFrame(drawPath); }
  window.addEventListener("resize", redraw);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(redraw);
  if ("ResizeObserver" in window && path) new ResizeObserver(redraw).observe(path);
  redraw();
})();
