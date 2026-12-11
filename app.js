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
  // Animate a DOM change with the View Transitions API when it's available.
  function transition(update) {
    if (document.startViewTransition && !reduceMotion.matches) document.startViewTransition(update);
    else update();
  }

  // ---------- theme: light / dark ----------
  var themeButton = document.querySelector(".theme");
  function currentTheme() { return root.dataset.theme || (darkQuery.matches ? "dark" : "light"); }
  function renderThemeButton() {
    var next = currentTheme() === "dark" ? "light" : "dark";
    themeButton.setAttribute("aria-label", "Switch to " + next + " theme");
    if (!root.dataset.theme) root.dataset.theme = currentTheme();
  }
  themeButton.addEventListener("click", function () {
    var next = currentTheme() === "dark" ? "light" : "dark";
    transition(function () { root.dataset.theme = next; });
    localStorage.setItem("theme", next);
    renderThemeButton();
  });
  darkQuery.addEventListener("change", function () {
    if (!localStorage.getItem("theme")) { root.dataset.theme = darkQuery.matches ? "dark" : "light"; }
    renderThemeButton();
  });
  renderThemeButton();

  // ---------- accent: one seed hue drives the whole palette ----------
  var seeds = Array.prototype.slice.call(document.querySelectorAll(".seed"));
  function renderSeeds() {
    var current = root.dataset.seed || "terracotta";
    seeds.forEach(function (b) { b.setAttribute("aria-pressed", b.dataset.seed === current ? "true" : "false"); });
  }
  seeds.forEach(function (b) {
    b.addEventListener("click", function () {
      transition(function () {
        if (b.dataset.seed === "terracotta") delete root.dataset.seed; else root.dataset.seed = b.dataset.seed;
        renderSeeds();
      });
      localStorage.setItem("seed", b.dataset.seed);
    });
  });
  renderSeeds();

  // ---------- nav ----------
  var nav = document.querySelector(".nav");
  function onScroll() { nav.classList.toggle("is-scrolled", window.scrollY > 8); }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  // ---------- work filter chips ----------
  var filterChips = Array.prototype.slice.call(document.querySelectorAll(".chips--filter .chip"));
  var filterable = Array.prototype.slice.call(document.querySelectorAll("[data-tags]"));
  var subhead = document.querySelector("[data-subhead]");
  filterChips.forEach(function (chip) {
    chip.addEventListener("click", function () {
      var f = chip.dataset.filter;
      transition(function () {
        filterChips.forEach(function (c) { c.setAttribute("aria-pressed", c === chip ? "true" : "false"); });
        filterable.forEach(function (el) { el.hidden = f !== "all" && el.dataset.tags.split(" ").indexOf(f) < 0; });
        if (subhead) subhead.hidden = !document.querySelector(".card[data-tags]:not([hidden])");
      });
    });
  });

  // ---------- compare slider ----------
  document.querySelectorAll(".compare").forEach(function (box) {
    var range = box.querySelector(".compare__range");
    function set(v) { box.style.setProperty("--pos", v + "%"); }
    range.addEventListener("input", function () { set(range.value); });
    // Pointer drags anywhere on the image, not just on the thumb.
    function fromPointer(e) {
      var r = box.getBoundingClientRect();
      var v = Math.max(0, Math.min(100, ((e.clientX - r.left) / r.width) * 100));
      range.value = v; set(v);
    }
    box.addEventListener("pointerdown", function (e) { box.setPointerCapture(e.pointerId); fromPointer(e); });
    box.addEventListener("pointermove", function (e) { if (box.hasPointerCapture(e.pointerId)) fromPointer(e); });
  });

  // ---------- case study table of contents ----------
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

  // ---------- terminal: real runs, typed out line by line ----------
  document.querySelectorAll("[data-type]").forEach(function (term) {
    var timer = null;
    function visiblePre() { return term.querySelector("pre:not([hidden])"); }
    function play() {
      var lines = Array.prototype.slice.call(visiblePre().querySelectorAll(".tl"));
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
      }, { threshold: 0.4 });
      seen.observe(term);
    }
  });
  document.querySelectorAll("[data-term-switch]").forEach(function (sw) {
    var term = sw.querySelector("[data-type]");
    var chips = Array.prototype.slice.call(sw.querySelectorAll(".chip"));
    chips.forEach(function (chip) {
      chip.addEventListener("click", function () {
        chips.forEach(function (c) { c.setAttribute("aria-pressed", c === chip ? "true" : "false"); });
        term.querySelectorAll("pre").forEach(function (p) { p.hidden = p.dataset.scn !== chip.dataset.scn; });
        if (term.play) term.play();
      });
    });
  });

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
