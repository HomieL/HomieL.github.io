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
  function currentTheme() {
    return root.dataset.theme || (darkQuery.matches ? "dark" : "light");
  }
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
  function onScroll() { nav.classList.toggle("is-scrolled", window.scrollY > 8); }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  // ---------- notes <-> hotspots ----------
  var bodies = Array.prototype.slice.call(document.querySelectorAll("[data-notes]"));

  bodies.forEach(function (body) {
    var pinned = null;
    function setActive(n) {
      body.classList.toggle("has-active", n !== null);
      body.querySelectorAll("[data-spot]").forEach(function (el) {
        el.classList.toggle("is-active", el.dataset.spot === n);
      });
      body.querySelectorAll(".leaders polyline").forEach(function (line) {
        line.classList.toggle("is-active", line.dataset.spot === n);
      });
    }
    body.querySelectorAll("[data-spot]").forEach(function (el) {
      var n = el.dataset.spot;
      el.addEventListener("mouseenter", function () { setActive(n); });
      el.addEventListener("mouseleave", function () { setActive(pinned); });
      el.addEventListener("focus", function () { setActive(n); });
      el.addEventListener("blur", function () { setActive(pinned); });
      if (el.classList.contains("spot")) {
        // Touch has no hover: a tap pins the note until the next tap.
        el.addEventListener("click", function () {
          pinned = pinned === n ? null : n;
          setActive(pinned);
          var note = body.querySelector(".notes__list [data-spot='" + n + "']");
          if (pinned && note && window.innerWidth <= 900) note.scrollIntoView({ block: "nearest", behavior: reduceMotion.matches ? "auto" : "smooth" });
        });
      }
    });
  });

  // Leader lines: from each hotspot, out to the edge of the window, then to its note.
  function drawLeaders(body) {
    var svg = body.querySelector(".leaders");
    if (!svg) return;
    svg.innerHTML = "";
    if (window.innerWidth <= 900) return;
    var box = body.getBoundingClientRect();
    var figure = body.querySelector(".window").getBoundingClientRect();
    var notes = body.querySelector(".notes").getBoundingClientRect();
    var notesOnRight = notes.left > figure.left;
    svg.setAttribute("viewBox", "0 0 " + box.width + " " + box.height);
    body.querySelectorAll(".notes__list [data-spot]").forEach(function (li) {
      var n = li.dataset.spot;
      var spot = body.querySelector(".spot[data-spot='" + n + "']");
      if (!spot) return;
      var s = spot.getBoundingClientRect();
      var l = li.getBoundingClientRect();
      var sx = s.left + s.width / 2 - box.left;
      var sy = s.top + s.height / 2 - box.top;
      var ty = l.top - box.top + 22;
      var edge = (notesOnRight ? figure.right + 14 : figure.left - 14) - box.left;
      var near = (notesOnRight ? notes.left - 12 : notes.right + 12) - box.left;
      var line = svgEl("polyline", { points: [sx, sy, edge, sy, near, ty].join(" ") });
      line.dataset.spot = n;
      svg.appendChild(line);
    });
  }
  function drawAllLeaders() { bodies.forEach(drawLeaders); }

  // ---------- tabs ----------
  document.querySelectorAll("[role='tablist']").forEach(function (list) {
    var tabs = Array.prototype.slice.call(list.querySelectorAll("[role='tab']"));
    function select(tab, focus) {
      tabs.forEach(function (t) {
        var on = t === tab;
        t.setAttribute("aria-selected", on ? "true" : "false");
        t.tabIndex = on ? 0 : -1;
        document.getElementById(t.getAttribute("aria-controls")).hidden = !on;
      });
      if (focus) tab.focus();
    }
    tabs.forEach(function (tab, i) {
      tab.addEventListener("click", function () { select(tab, false); });
      tab.addEventListener("keydown", function (e) {
        var j = null;
        if (e.key === "ArrowRight") j = (i + 1) % tabs.length;
        if (e.key === "ArrowLeft") j = (i - 1 + tabs.length) % tabs.length;
        if (e.key === "Home") j = 0;
        if (e.key === "End") j = tabs.length - 1;
        if (j !== null) { e.preventDefault(); select(tabs[j], true); }
      });
    });
  });

  // ---------- terminal: lines arrive one by one when it scrolls into view ----------
  document.querySelectorAll("[data-type]").forEach(function (term) {
    var lines = Array.prototype.slice.call(term.querySelectorAll(".tl"));
    var timer = null;
    function play() {
      if (reduceMotion.matches) return;
      clearInterval(timer);
      term.classList.add("is-typing");
      lines.forEach(function (l) { l.classList.remove("is-shown"); });
      var i = 0;
      timer = setInterval(function () {
        if (i >= lines.length) { clearInterval(timer); term.classList.remove("is-typing"); return; }
        lines[i++].classList.add("is-shown");
      }, 140);
    }
    term.querySelector(".replay").addEventListener("click", play);
    if ("IntersectionObserver" in window) {
      var seen = new IntersectionObserver(function (entries) {
        if (entries[0].isIntersecting) { play(); seen.disconnect(); }
      }, { threshold: 0.45 });
      seen.observe(term);
    }
  });

  // ---------- path ----------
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

  // ---------- layout-dependent drawing ----------
  var raf = null;
  function redraw() {
    cancelAnimationFrame(raf);
    raf = requestAnimationFrame(function () { drawAllLeaders(); drawPath(); });
  }
  window.addEventListener("resize", redraw);
  document.querySelectorAll(".window img").forEach(function (img) {
    if (!img.complete) img.addEventListener("load", redraw);
  });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(redraw);
  if ("ResizeObserver" in window) new ResizeObserver(redraw).observe(document.body);
  redraw();
})();
