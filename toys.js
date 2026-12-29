// The playable demos on the home page. Markup and wording are in tools/toys.py.
(function () {
  "use strict";
  var still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  function each(list, fn) { Array.prototype.forEach.call(list, fn); }
  function kit(name) {
    var el = document.querySelector('[data-toy="' + name + '"]');
    if (!el) return null;
    return {
      el: el,
      one: function (q) { return el.querySelector(q); },
      all: function (q) { return el.querySelectorAll(q); },
      btn: function (k) { return el.querySelector('[data-do="' + k + '"]'); },
      show: function (keys) { each(el.querySelectorAll("[data-do]"), function (b) { b.hidden = keys.indexOf(b.dataset.do) < 0; }); },
      say: function (text, mood) { var v = el.querySelector(".verdict"); v.textContent = text; v.dataset.mood = mood || ""; }
    };
  }

  // ---------- 1. cut a stream while the model is thinking ----------
  (function () {
    var t = kit("stream"); if (!t) return;
    var words = t.one(".think__text").textContent.trim().split(/\s+/);
    var found = words.indexOf("13");               // from here on the model knows
    var out = t.one(".think__text"), ans = t.one(".answer"), think = t.one(".think");
    var i = 0, timer = null, idle = null, touched = false;

    function clear() { clearInterval(timer); clearTimeout(idle); }
    function finish(text, ok, line) {
      think.classList.add("is-closed");
      ans.textContent = text;
      ans.dataset.mood = ok ? "good" : "bad";
      t.say(line, ok ? "good" : "bad");
      t.show(["again"]);
    }
    function word(n) {
      var s = document.createElement("span");
      s.textContent = words[n] + " ";
      out.appendChild(s);
    }
    function run(resumed) {
      clear();
      t.show(resumed ? [] : ["cut"]);
      timer = setInterval(function () {
        if (i < words.length) { word(i++); return; }
        clear();
        if (resumed) { finish("No. 221 = 13 × 17.", true, "It picked up mid-thought and got the same answer it would have given anyway."); return; }
        finish("No. 221 = 13 × 17.", true, touched ? "Correct, because you let it finish." : "Correct, because nobody interrupted it. Your turn.");
        if (!touched) idle = setTimeout(start, 5000);
      }, still ? 60 : 230);
    }
    function start() {
      clear();
      i = 0; out.textContent = ""; ans.textContent = ""; ans.dataset.mood = "";
      think.classList.remove("is-closed", "is-cut");
      t.say("Cut it before it gets to 13.");
      run(false);
    }
    t.btn("cut").addEventListener("click", function () {
      touched = true; clear();
      if (!i) word(i++);
      think.classList.add("is-cut");
      t.say("Connection lost. How do you want to pick it up?");
      t.show(["text", "ids"]);
      t.btn("text").focus({ preventScroll: true });
    });
    t.btn("text").addEventListener("click", function () {
      think.classList.remove("is-cut");
      var tag = document.createElement("mark");
      tag.textContent = "</think>";
      out.appendChild(tag);
      if (i > found + 4) finish("No. 221 = 13 × 17.", true, "Lucky. It had already found the answer when you cut it. Try earlier.");
      else finish("Yes, 221 is prime.", false, "Wrong, and still a 200. The chat template closed the thinking block, so it answered with half a thought.");
    });
    t.btn("ids").addEventListener("click", function () { think.classList.remove("is-cut"); run(true); });
    t.btn("again").addEventListener("click", function () { touched = true; start(); });
    start();
  })();

  // ---------- 2. overload ----------
  (function () {
    var t = kit("load"); if (!t) return;
    var range = t.one("#toy-load"), fix = t.one("#toy-fix"), dots = t.all(".dots i");
    // A fixed shuffle, so the dots change in place instead of filling up like a progress bar.
    var order = [], seed = 7;
    for (var n = 0; n < dots.length; n++) order.push(n);
    for (var k = order.length - 1; k > 0; k--) { seed = (seed * 16807) % 2147483647; var j = seed % (k + 1), x = order[k]; order[k] = order[j]; order[j] = x; }
    function draw() {
      var load = +range.value, served = Math.round(100 / load), over = load > 1;
      order.forEach(function (d, r) { dots[d].className = !over ? "ok" : r < served ? "late" : "no"; });
      var pct = !over ? 100 : fix.checked ? 0 : 100 - served;
      t.one('[data-out="load"]').textContent = load + "×";
      var p = t.one('[data-out="pct"]');
      p.textContent = pct + "% on time";
      p.dataset.mood = pct >= 90 ? "good" : "bad";
      range.style.setProperty("--v", (load - 1) / 19 * 100 + "%");
      t.say(!over ? "Everyone gets served, and the number is right."
        : fix.checked ? "Now it says what’s going on: " + served + " waited too long, " + (100 - served) + " never got in."
        : load >= 10 ? (100 - served) + " of 100 were turned away in no time at all, so the metric counts them as fast."
        : "Push the load up and watch the number improve.", over && !fix.checked && load >= 10 ? "bad" : "");
    }
    range.addEventListener("input", draw);
    fix.addEventListener("change", draw);
    draw();
  })();

  // ---------- 3. the shop ----------
  (function () {
    var t = kit("shop"); if (!t) return;
    var rows = Array.prototype.map.call(t.all("tbody tr"), function (tr) {
      return { tr: tr, price: +tr.querySelector('[data-c="price"]').textContent.slice(1), stock0: +tr.querySelector('[data-c="stock"]').textContent };
    });
    var buys = [0, 1, 2, 0, 3, 2, 1, 0, 3, 1, 2, 3], timer = null, step, orders, broken;
    function cell(r, c) { return r.tr.querySelector('[data-c="' + c + '"]'); }
    function paint(r) {
      var zero = broken && r.bad;
      cell(r, "price").textContent = "$" + (zero ? 0 : r.price);
      r.tr.dataset.mood = zero ? "bad" : "";
      cell(r, "stock").textContent = r.stock;
    }
    function buy() {
      var r = rows[buys[step++ % buys.length]];
      if (r.stock < 2) return;
      r.stock--;
      if (broken !== null) {
        r.since++; orders++;
        if (r.bad) r.free++;
        t.one('[data-out="orders"]').textContent = orders;
        if (orders === 4) { t.show(["restore", "unwrite"]); t.say("People are getting lamps for free. Fix it.", "bad"); }
        if (orders >= 14) clearInterval(timer);
      }
      paint(r);
      r.tr.classList.remove("is-hit"); void r.tr.offsetWidth; r.tr.classList.add("is-hit");
    }
    function start() {
      clearInterval(timer);
      step = 0; orders = 0; broken = null;
      rows.forEach(function (r, n) { r.stock = r.stock0; r.since = 0; r.free = 0; r.bad = n === 0 || n === 2; cell(r, "flag").textContent = ""; paint(r); });
      t.one('[data-out="orders"]').textContent = 0;
      t.say("The shop is open and people are buying.");
      t.show(["deploy"]);
      if (!still) timer = setInterval(buy, 1400);
    }
    function done(line, mood) { clearInterval(timer); t.say(line, mood); t.show(["again"]); }
    t.btn("deploy").addEventListener("click", function () {
      clearInterval(timer);
      broken = true;
      rows.forEach(function (r) { r.snap = r.stock; paint(r); });
      t.say("Two prices just went to $0. Orders keep coming in.", "bad");
      t.show([]);
      if (still) { for (var n = 0; n < 6; n++) buy(); } else timer = setInterval(buy, 650);
    });
    t.btn("restore").addEventListener("click", function () {
      broken = false;
      var lost = orders;
      rows.forEach(function (r) {
        r.stock = r.snap; paint(r);
        if (r.since) { cell(r, "flag").textContent = r.since + " sold, now unsold"; r.tr.dataset.mood = "lost"; }
      });
      done("Prices are back. The " + lost + " orders since the deploy are gone from the stock count, and nothing warned you.", "bad");
    });
    t.btn("unwrite").addEventListener("click", function () {
      broken = false;
      var free = 0;
      rows.forEach(function (r) {
        paint(r); free += r.free;
        if (r.free) { cell(r, "flag").textContent = r.free + (r.free > 1 ? " orders" : " order") + " at $0, check"; r.tr.dataset.mood = "warn"; }
      });
      done("Prices are back and every sale still counts. " + free + " orders went out at $0, so those are flagged for a person.", "good");
    });
    t.btn("again").addEventListener("click", start);
    start();
  })();

  // ---------- 4. spot the regression ----------
  (function () {
    var t = kit("spot"); if (!t) return;
    var img = t.one("[data-after]"), first = img.getAttribute("src"), firstAlt = img.alt, cap = img.closest("figure").querySelector("figcaption"), capText = cap.textContent;
    var says = {
      buy: "That one was asked for. Something else is wrong.",
      wish: "It moved up because there was room. Harmless.",
      text: "Same words, just higher up the page.",
      none: "Nothing changed up here."
    };
    function solve(line) {
      img.src = "/img/ui-sentinel/verdict.png";
      img.alt = "UI Sentinel’s result: the blue button is marked as the change that was asked for, and the cut-off price as a regression.";
      cap.textContent = "UI Sentinel’s result";
      t.el.classList.add("is-solved");
      t.say(line, "good");
      t.show(["pixels", "again"]);
    }
    each(t.all(".spot__hit"), function (b) {
      b.addEventListener("click", function () {
        if (b.dataset.hit === "price") solve("Yes. The new layout squeezed the price down to “$…”, so nobody can see what the lamp costs.");
        else t.say(says[b.dataset.hit]);
      });
    });
    t.btn("show").addEventListener("click", function () { solve("The price. The new layout squeezed it down to “$…”, so nobody can see what the lamp costs."); });
    t.btn("pixels").addEventListener("click", function () {
      img.src = "/img/ui-sentinel/pixels.png";
      img.alt = "Pixel diff of the same page: the price, buttons, description and footer are all outlined in red.";
      cap.textContent = "Pixel diff";
      t.say("Everything that moved is red. The price is in there somewhere.", "bad");
      t.show(["again"]);
    });
    t.btn("again").addEventListener("click", function () {
      img.src = first; img.alt = firstAlt; cap.textContent = capText;
      t.el.classList.remove("is-solved");
      t.say("One thing on the right is broken.");
      t.show(["show"]);
    });
  })();

  // ---------- 5. three stuck jobs ----------
  (function () {
    var t = kit("jobs"); if (!t) return;
    each(t.all("li"), function (li) {
      var b = li.querySelector("button"), why = li.querySelector(".why");
      b.addEventListener("click", function () {
        var open = why.hidden;
        why.hidden = !open;
        b.setAttribute("aria-expanded", open ? "true" : "false");
        b.textContent = open ? "Close" : "Ask why";
      });
    });
  })();
})();
