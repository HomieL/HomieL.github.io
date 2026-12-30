// Theme, switches in figures and transcripts, pull request highlights, case study contents, system diagrams.
// Nothing here is needed to read the page.
(function () {
  "use strict";

  var root = document.documentElement;
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  var darkQuery = window.matchMedia("(prefers-color-scheme: dark)");
  function all(sel, from) { return Array.prototype.slice.call((from || document).querySelectorAll(sel)); }

  // ---------- theme ----------
  var themeButton = document.querySelector(".theme");
  function currentTheme() { return root.dataset.theme || (darkQuery.matches ? "dark" : "light"); }
  function renderThemeButton() {
    var next = currentTheme() === "dark" ? "light" : "dark";
    themeButton.firstElementChild.textContent = next === "dark" ? "Dark" : "Light";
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

  // ---------- the top bar gets a line under it once the page has moved ----------
  var bar = document.querySelector(".top");
  function stick() { bar.classList.toggle("is-stuck", window.scrollY > 8); }
  window.addEventListener("scroll", stick, { passive: true });
  stick();

  // ---------- figures and transcripts: every state is in the page, a switch shows one ----------
  all("[data-fig]").forEach(function (fig) {
    var buttons = all(".switch button", fig);
    var states = all("[data-state]", fig);
    function show(key) {
      fig.dataset.mode = key;
      buttons.forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.to === key)); });
      states.forEach(function (s) { s.hidden = s.dataset.state !== key; });
    }
    buttons.forEach(function (b) { b.addEventListener("click", function () { show(b.dataset.to); }); });
  });

  // ---------- comparing two reviews: follows the mouse, drags on touch, arrow keys through the range input ----------
  var finePointer = window.matchMedia("(hover: hover) and (pointer: fine)");
  all(".compare").forEach(function (box) {
    var range = box.querySelector(".compare__range");
    function set(v) { range.value = v; box.style.setProperty("--pos", v + "%"); }
    range.addEventListener("input", function () { set(range.value); });
    box.addEventListener("pointermove", function (e) {
      if (!finePointer.matches) return;
      var r = box.getBoundingClientRect();
      set(Math.round(Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)) * 1000) / 10);
    });
  });

  // ---------- pointing at a pull request shows where it sits in the figure ----------
  all(".project").forEach(function (project) {
    var parts = all("[data-part]", project).filter(function (el) { return el.tagName !== "LI"; });
    if (!parts.length) return;
    all("li[data-part]", project).forEach(function (li) {
      function mark(on) {
        parts.forEach(function (el) { el.classList.toggle("is-dim", on && el.dataset.part.split(" ").indexOf(li.dataset.part) < 0); });
      }
      li.addEventListener("mouseenter", function () { mark(true); });
      li.addEventListener("mouseleave", function () { mark(false); });
      li.addEventListener("focusin", function () { mark(true); });
      li.addEventListener("focusout", function () { mark(false); });
    });
  });

  // ---------- case study table of contents: highlight the section in view ----------
  var tocLinks = Array.prototype.slice.call(document.querySelectorAll(".toc a"));
  if (tocLinks.length && "IntersectionObserver" in window) {
    var byId = {};
    tocLinks.forEach(function (a) { byId[a.getAttribute("href").slice(1)] = a; });
    var visible = {};
    var spy = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { visible[e.target.id] = e.isIntersecting; });
      var current = null;
      document.querySelectorAll(".sec").forEach(function (s) { if (!current && visible[s.id]) current = s.id; });
      if (!current) return;
      tocLinks.forEach(function (a) {
        var on = a === byId[current];
        a.classList.toggle("is-current", on);
        if (on) a.setAttribute("aria-current", "location"); else a.removeAttribute("aria-current");
      });
    }, { rootMargin: "-20% 0px -60% 0px" });
    document.querySelectorAll(".sec").forEach(function (s) { spy.observe(s); });
  }

  // ---------- interactive system diagrams ----------
  var SVG = "http://www.w3.org/2000/svg";
  function svgEl(name, attrs) {
    var el = document.createElementNS(SVG, name);
    for (var k in attrs) el.setAttribute(k, attrs[k]);
    return el;
  }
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

    // A heavier line is drawn over one edge, from its start to its end.
    function travel(path, token) {
      return new Promise(function (resolve) {
        if (!path || reduceMotion.matches) return resolve();
        var len = path.getTotalLength();
        var line = svgEl("path", { d: path.getAttribute("d"), class: "fl-run", "stroke-dasharray": len, "stroke-dashoffset": len });
        svg.appendChild(line);
        var start = null;
        var dur = Math.max(450, Math.min(1100, len * 2.2));
        function frame(t) {
          if (token !== run) { line.remove(); return resolve(); }
          if (start === null) start = t;
          var k = Math.min(1, (t - start) / dur);
          line.setAttribute("stroke-dashoffset", len * (1 - ease(k)));
          if (k < 1) requestAnimationFrame(frame); else { line.remove(); resolve(); }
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
          setPlaying(false, "Play the flow");
        activate(i, token);
      });
    });
  });
})();
