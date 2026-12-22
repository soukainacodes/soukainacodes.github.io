/* Soukaina Mahboub Mehboub · CV site spatial AR immersion & behaviour. No dependencies. */
(function () {
  "use strict";

  var doc = document.documentElement;
  var RM = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  var store = {
    get: function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  };
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* ---------- theme ---------- */
  var themeBtn = $("#themeBtn");
  function syncThemeLabel() {
    if (!themeBtn) return;
    var cur = doc.getAttribute("data-theme") || "dark";
    themeBtn.setAttribute("aria-pressed", cur === "light" ? "true" : "false");
    themeBtn.title = cur === "light" ? themeBtn.dataset.dark : themeBtn.dataset.light;
  }
  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      var next = doc.getAttribute("data-theme") === "light" ? "dark" : "light";
      doc.setAttribute("data-theme", next);
      store.set("theme", next);
      syncThemeLabel();
    });
    syncThemeLabel();
  }

  /* ---------- language choice is remembered ---------- */
  $$(".langs a").forEach(function (a) {
    a.addEventListener("click", function () {
      store.set("lang", a.dataset.lang);
      if (location.hash) a.href = a.getAttribute("href").split("#")[0] + location.hash;
    });
  });

  /* ---------- mobile menu ---------- */
  var menuBtn = $("#menuBtn"), nav = $("#nav"), menuLbl = $("#menuLbl");
  function setMenu(open) {
    if (!menuBtn) return;
    menuBtn.setAttribute("aria-expanded", open ? "true" : "false");
    nav.classList.toggle("open", open);
    menuLbl.textContent = open ? menuBtn.dataset.close : menuBtn.dataset.open;
  }
  if (menuBtn) {
    menuBtn.addEventListener("click", function () { setMenu(menuBtn.getAttribute("aria-expanded") !== "true"); });
    $$("a", nav).forEach(function (a) { a.addEventListener("click", function () { setMenu(false); }); });
    document.addEventListener("keydown", function (ev) {
      if (ev.key === "Escape" && menuBtn.getAttribute("aria-expanded") === "true") { setMenu(false); menuBtn.focus(); }
    });
  }

  /* ---------- email, assembled at runtime ---------- */
  $$(".js-mail").forEach(function (a) {
    var rev = function (s) { return s.split("").reverse().join(""); };
    var addr = rev(a.dataset.u) + "@" + rev(a.dataset.d);
    a.textContent = addr;
    a.href = "mai" + "lto:" + addr;
  });

  /* ---------- live clock, Reykjavík ---------- */
  var clock = $("#clock");
  if (clock) {
    var fmt;
    try { fmt = new Intl.DateTimeFormat("en-GB", { hour: "2-digit", minute: "2-digit", second: "2-digit", hour12: false, timeZone: "Atlantic/Reykjavik" }); } catch (e) { fmt = null; }
    var tick = function () {
      var d = new Date();
      clock.textContent = fmt ? fmt.format(d) : d.toISOString().slice(11, 19);
      clock.setAttribute("datetime", d.toISOString());
    };
    tick();
    setInterval(tick, 1000);
  }

  /* ---------- scramble / decrypt text ---------- */
  var GLYPHS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789#$%&*+=<>/\\|";
  function scramble(el) {
    if (el.dataset.scrDone) return;
    el.dataset.scrDone = "1";
    if (RM) return;
    var text = el.textContent;
    var real = document.createElement("span");
    real.className = "scr-real";
    real.textContent = text;
    var ov = document.createElement("span");
    ov.className = "scr-ov";
    ov.setAttribute("aria-hidden", "true");
    el.textContent = "";
    el.appendChild(real);
    el.appendChild(ov);
    el.classList.add("scr-host", "scr-run");
    var len = text.length;
    var dur = Math.min(1000, 380 + len * 36);
    var t0 = performance.now();
    var lastSwap = 0, rnd = [];
    function frame(now) {
      var p = Math.min(1, (now - t0) / dur);
      if (now - lastSwap > 45) {
        lastSwap = now;
        rnd = [];
        for (var j = 0; j < len; j++) rnd.push(GLYPHS[(Math.random() * GLYPHS.length) | 0]);
      }
      var html = "";
      for (var i = 0; i < len; i++) {
        var ch = text[i];
        var at = (i / len) * 0.75;
        if (ch === " " || p >= at + 0.25) html += ch.replace(/&/g, "&amp;").replace(/</g, "&lt;");
        else if (p < at) html += "<span class=\"g\" style=\"opacity:.25\">" + rnd[i].replace(/&/g, "&amp;").replace(/</g, "&lt;") + "</span>";
        else html += "<span class=\"g\">" + rnd[i].replace(/&/g, "&amp;").replace(/</g, "&lt;") + "</span>";
      }
      ov.innerHTML = html;
      if (p < 1) requestAnimationFrame(frame);
      else { el.classList.remove("scr-run"); ov.remove(); }
    }
    requestAnimationFrame(frame);
  }

  /* ---------- typed terminal intro ---------- */
  var term = $("#term");
  if (term && !RM) {
    var input = $("[data-type]", term);
    var rows = $$(".t-out .t-row", term);
    var last = $(".t-last", term);
    var cmd = input.textContent;
    term.classList.add("pending");
    input.textContent = "";
    input.classList.add("t-typing");
    var i = 0;
    var type = function () {
      if (i <= cmd.length) {
        input.textContent = cmd.slice(0, i++);
        setTimeout(type, i < 3 ? 150 : 34 + Math.random() * 48);
        return;
      }
      input.classList.remove("t-typing");
      rows.forEach(function (r, k) { setTimeout(function () { r.classList.add("on"); }, 120 + k * 85); });
      setTimeout(function () { last.classList.add("on"); term.classList.remove("pending"); }, 200 + rows.length * 85);
    };
    setTimeout(type, 380);
  }

  /* ---------- 3D AR spatial tilt + cursor specular glare ---------- */
  var finePointer = window.matchMedia && matchMedia("(pointer: fine)").matches;
  if (!RM && finePointer) {
    $$("[data-tilt]").forEach(function (card) {
      card.addEventListener("pointermove", function (ev) {
        var r = card.getBoundingClientRect();
        var x = (ev.clientX - r.left) / r.width;
        var y = (ev.clientY - r.top) / r.height;
        var rx = (0.5 - y) * 7;
        var ry = (x - 0.5) * 7;
        card.classList.add("tilting");
        card.style.setProperty("--mx", (x * 100).toFixed(1) + "%");
        card.style.setProperty("--my", (y * 100).toFixed(1) + "%");
        card.style.setProperty("--glare-op", "1");
        card.style.transform = "perspective(1100px) rotateX(" + rx.toFixed(2) + "deg) rotateY(" + ry.toFixed(2) + "deg) translateZ(6px)";
      });
      card.addEventListener("pointerleave", function () {
        card.classList.remove("tilting");
        card.style.setProperty("--glare-op", "0");
        card.style.transform = "";
      });
    });
  }

  /* ---------- 3D perspective spatial AR canvas (scroll-zoom + pointer/tilt parallax) ---------- */
  var canvas = $("#arCanvas");
  var ptrX = 0, ptrY = 0, smoothX = 0, smoothY = 0, scrollZ = 0, smoothZ = 0;
  if (canvas && !RM && canvas.getContext) {
    var ctx = canvas.getContext("2d");
    var W = 0, H = 0, DPR = Math.min(window.devicePixelRatio || 1, 2);
    var nodes = [];
    for (var n = 0; n < 44; n++) {
      nodes.push({
        x: (Math.random() - 0.5) * 2.2,
        y: (Math.random() - 0.5) * 1.7,
        z: Math.random() * 5 + 0.4,
        s: Math.random() * 1.6 + 0.7
      });
    }
    function resizeCanvas() {
      W = window.innerWidth;
      H = window.innerHeight;
      canvas.width = Math.floor(W * DPR);
      canvas.height = Math.floor(H * DPR);
      ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
    }
    resizeCanvas();
    window.addEventListener("resize", resizeCanvas);
    window.addEventListener("pointermove", function (ev) {
      ptrX = (ev.clientX / Math.max(1, W) - 0.5) * 2;
      ptrY = (ev.clientY / Math.max(1, H) - 0.5) * 2;
    }, { passive: true });
    if (window.DeviceOrientationEvent) {
      window.addEventListener("deviceorientation", function (ev) {
        if (ev.gamma != null && ev.beta != null) {
          ptrX = Math.max(-1, Math.min(1, ev.gamma / 35));
          ptrY = Math.max(-1, Math.min(1, (ev.beta - 45) / 35));
        }
      }, { passive: true });
    }

    var rafId = 0;
    function drawAR() {
      smoothX += (ptrX - smoothX) * 0.06;
      smoothY += (ptrY - smoothY) * 0.06;
      smoothZ += (scrollZ - smoothZ) * 0.1;

      ctx.clearRect(0, 0, W, H);
      var light = doc.getAttribute("data-theme") === "light";
      var strokeRGB = light ? "59, 118, 0" : "195, 245, 60";
      var cx = W * 0.52 - smoothX * 42;
      var cy = H * 0.42 - smoothY * 28;
      var fov = Math.min(W, H) * 0.75;

      // Concentric perspective depth frames that zoom toward viewer on scroll
      ctx.lineWidth = 1;
      for (var ring = 0; ring < 7; ring++) {
        var z = ((ring - (smoothZ * 0.0022)) % 7 + 7) % 7 + 0.35;
        var scale = fov / (z * 420);
        var rw = W * 0.72 * scale;
        var rh = H * 0.62 * scale;
        var alpha = Math.max(0, Math.min(light ? 0.09 : 0.12, (1 - z / 7.5) * (light ? 0.11 : 0.15)));
        if (alpha < 0.008) continue;
        ctx.strokeStyle = "rgba(" + strokeRGB + "," + alpha.toFixed(3) + ")";
        ctx.strokeRect(cx - rw * 0.5, cy - rh * 0.5, rw, rh);
      }

      // Spatial telemetry nodes zooming through depth
      for (var k = 0; k < nodes.length; k++) {
        var nd = nodes[k];
        var nz = ((nd.z - smoothZ * 0.0018) % 5 + 5) % 5 + 0.25;
        var sx = cx + (nd.x * fov * 0.55) / nz;
        var sy = cy + (nd.y * fov * 0.55) / nz;
        if (sx < -20 || sx > W + 20 || sy < -20 || sy > H + 20) continue;
        var a = Math.max(0, Math.min(light ? 0.32 : 0.45, (1 - nz / 5.2) * (light ? 0.35 : 0.5)));
        var rad = Math.max(0.8, (nd.s * 1.7) / nz);
        ctx.fillStyle = "rgba(" + strokeRGB + "," + a.toFixed(3) + ")";
        ctx.beginPath();
        ctx.arc(sx, sy, rad, 0, Math.PI * 2);
        ctx.fill();
      }
      if (!document.hidden) rafId = requestAnimationFrame(drawAR);
    }
    document.addEventListener("visibilitychange", function () {
      if (!document.hidden) { cancelAnimationFrame(rafId); rafId = requestAnimationFrame(drawAR); }
    });
    rafId = requestAnimationFrame(drawAR);
  }

  /* ---------- reveal on scroll, staggered zoom-in ---------- */
  var revealables = $$(".reveal");
  var heads = $$(".sec-h");
  var scrambles = $$("[data-scramble]");
  var meters = $$(".meters");
  var langs = $$(".lg");

  function showAll() {
    revealables.forEach(function (el) { el.classList.add("in"); });
    heads.forEach(function (el) { el.classList.add("in"); });
    meters.forEach(function (el) { el.classList.add("lit"); });
    langs.forEach(function (el) { el.classList.add("in"); });
  }

  if (RM || !("IntersectionObserver" in window)) {
    showAll();
  } else {
    var io = new IntersectionObserver(function (entries) {
      var hits = entries.filter(function (en) { return en.isIntersecting; })
        .sort(function (a, b) { return a.boundingClientRect.top - b.boundingClientRect.top || a.boundingClientRect.left - b.boundingClientRect.left; });
      hits.forEach(function (en, k) {
        var el = en.target;
        el.style.setProperty("--d", Math.min(k * 0.08, 0.42) + "s");
        el.classList.add("in");
        if (el.classList.contains("sec-h")) { var s = $("[data-scramble]", el); if (s) scramble(s); }
        if (el.classList.contains("stat")) { var v = $("[data-scramble]", el); if (v) setTimeout(function () { scramble(v); }, k * 110); }
        if (el.classList.contains("meters")) el.classList.add("lit");
        io.unobserve(el);
      });
    }, { rootMargin: "0px 0px -6% 0px", threshold: 0.1 });
    revealables.concat(heads, meters).forEach(function (el) { io.observe(el); });
  }

  /* ---------- scroll-linked: progress, hero depth zoom, spotlight zoom, timeline, HUD ---------- */
  var bar = $("#progBar"), secIdx = $("#secIdx"), secName = $("#secName"), secPct = $("#secPct");
  var hudDepth = $("#hudDepth"), hudZoom = $("#hudZoom");
  var hero = $("#hero"), heroStage = $("#heroStage");
  var zoomEls = $$("[data-zoom]");
  var sections = $$("main .sec");
  var navLinks = {};
  $$("[data-nav]").forEach(function (a) { navLinks[a.dataset.nav] = a; });
  var grid = $(".bg-grid");
  var tl = $("#timeline"), tlFill = $("#tlFill"), tlItems = $$(".tl-i");
  var currentId = null, ticking = false;

  function onScroll() {
    ticking = false;
    var y = window.scrollY || window.pageYOffset;
    var vh = window.innerHeight;
    var max = Math.max(1, document.documentElement.scrollHeight - vh);
    var p = Math.min(1, Math.max(0, y / max));
    scrollZ = y;

    if (bar) bar.style.setProperty("--p", p.toFixed(4));
    if (secPct) secPct.textContent = Math.round(p * 100) + "%";
    if (hudDepth) hudDepth.textContent = (p * 4.2).toFixed(2) + "m";
    if (hudZoom) hudZoom.textContent = (1 + p * 0.35).toFixed(2) + "×";

    var probe = vh * 0.33, cur = null;
    for (var i = 0; i < sections.length; i++) {
      var r = sections[i].getBoundingClientRect();
      if (r.top <= probe) cur = sections[i];
    }
    var id = cur ? cur.id : null;
    if (id !== currentId) {
      currentId = id;
      if (secIdx) secIdx.textContent = cur ? cur.dataset.sec : "00";
      if (secName) {
        var label = cur && navLinks[id] ? navLinks[id].lastChild.textContent : "whoami";
        secName.textContent = label.toLowerCase();
      }
      Object.keys(navLinks).forEach(function (k) {
        if (k === id) navLinks[k].setAttribute("aria-current", "true");
        else navLinks[k].removeAttribute("aria-current");
      });
    }

    if (!RM) {
      if (grid) grid.style.setProperty("--par", (-(y * 0.16) % 56).toFixed(1) + "px");

      // Hero gentle depth zoom-in & recede as user dives into the page
      if (hero && heroStage && window.innerWidth > 900) {
        var hr = hero.getBoundingClientRect();
        var hp = Math.min(1, Math.max(0, -hr.top / Math.max(1, hr.height * 0.9)));
        heroStage.style.setProperty("--hz", (1 + hp * 0.06).toFixed(4));
        heroStage.style.setProperty("--hy", (hp * 36).toFixed(1) + "px");
        heroStage.style.setProperty("--ho", Math.max(0.2, 1 - hp * 0.85).toFixed(3));
      } else if (heroStage) {
        heroStage.style.setProperty("--hz", "1");
        heroStage.style.setProperty("--hy", "0px");
        heroStage.style.setProperty("--ho", "1");
      }

      // Spotlight smooth zoom-into-focus as it approaches viewport center
      zoomEls.forEach(function (el) {
        var zr = el.getBoundingClientRect();
        var centerDist = Math.abs((zr.top + zr.height * 0.5) - vh * 0.5) / Math.max(1, vh);
        var zScale = Math.max(0.955, 1.0 - Math.min(1, centerDist) * 0.045);
        el.style.setProperty("--sz", zScale.toFixed(4));
      });

      if (tl && tlFill) {
        var tr = tl.getBoundingClientRect();
        var line = vh * 0.62;
        var f = Math.min(1, Math.max(0, (line - tr.top) / tr.height));
        tl.style.setProperty("--tl", f.toFixed(4));
        tlItems.forEach(function (it) {
          if (it.getBoundingClientRect().top + 10 < line) it.classList.add("passed");
          else it.classList.remove("passed");
        });
      }
      langs.forEach(function (lg) {
        if (!lg.classList.contains("in") && lg.getBoundingClientRect().top < vh * 0.92) lg.classList.add("in");
      });
    }
  }
  if (RM) {
    if (tl) tl.style.setProperty("--tl", "1");
    tlItems.forEach(function (it) { it.classList.add("passed"); });
  }
  window.addEventListener("scroll", function () {
    if (!ticking) { ticking = true; requestAnimationFrame(onScroll); }
  }, { passive: true });
  window.addEventListener("resize", onScroll);
  onScroll();

  if (RM) scrambles.forEach(function (el) { el.dataset.scrDone = "1"; });
})();
