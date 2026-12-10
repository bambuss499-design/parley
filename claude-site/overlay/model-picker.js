/* ───────────────────────────────────────────────────────────────────────────
   Model picker over the original UI — mirrors claude.ai's composer menu:

     ├ Opus 4.5      For complex tasks            ✓
     ├ Sonnet 4.6    Most efficient for everyday tasks
     ├ …
     ├──────────────
     ├ Effort                                Low  ›
     ├──────────────
     └ More models                                ›   → flyout (Mythos 5.2)

   Reads the app's persona table (window.__cui.personas) and writes the choice
   into its store (window.__cui.settings). Left *or* right click opens it.
   ─────────────────────────────────────────────────────────────────────────── */
(function () {
  "use strict";

  var TIER_ORDER = { Flagship: 0, Opus: 1, Sonnet: 2, Haiku: 3 };
  /* Every model sits in the main list now; only Mythos keeps its own entry
     inside "More models", where it is badged. */
  var SUB_ONLY = { "mythos-5-2": true };
  var TAGS = { "mythos-5-2": "CVP: Defense Access" };

  var EFFORTS = [
    { id: "low", label: "Low", cap: 1024 },
    { id: "medium", label: "Medium", cap: 2048 },
    { id: "high", label: "High", cap: 4096 },
    { id: "extra", label: "Extra high", cap: 8192 },
    { id: "max", label: "Max", cap: 16000 },
  ];

  var FALLBACK = [
    { id: "fable-5-2", name: "Fable 5.2", tier: "Flagship", blurb: "For your toughest challenges" },
    { id: "opus-5-5", name: "Opus 5.5", tier: "Opus", blurb: "For complex tasks" },
    { id: "sonnet-5-5", name: "Sonnet 5.5", tier: "Sonnet", blurb: "Most efficient for everyday tasks" },
    { id: "haiku-5-5", name: "Haiku 5.5", tier: "Haiku", blurb: "Fastest for quick answers" },
    { id: "mythos-5-2", name: "Mythos 5.2", tier: "Flagship", blurb: "Verified organizations only" },
    { id: "fable-5-1", name: "Fable 5.1", tier: "Flagship", blurb: "Previous flagship" },
    { id: "fable-5", name: "Fable 5", tier: "Flagship", blurb: "First Mythos-class release" },
    { id: "opus-5", name: "Opus 5", tier: "Opus", blurb: "Previous Opus generation" },
    { id: "opus-4-8", name: "Opus 4.8", tier: "Opus", blurb: "Earlier Opus release" },
    { id: "opus-4-7", name: "Opus 4.7", tier: "Opus", blurb: "Earlier Opus release" },
    { id: "opus-4-6", name: "Opus 4.6", tier: "Opus", blurb: "Earlier Opus release" },
    { id: "opus-4-5", name: "Opus 4.5", tier: "Opus", blurb: "Retires Jan 22, 2027" },
    { id: "sonnet-5", name: "Sonnet 5", tier: "Sonnet", blurb: "Previous Sonnet generation" },
    { id: "sonnet-4-6", name: "Sonnet 4.6", tier: "Sonnet", blurb: "Left the picker Dec 8, 2026" },
    { id: "haiku-4-5", name: "Haiku 4.5", tier: "Haiku", blurb: "Left the picker Oct 29, 2026" },
  ];

  var CHECK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m5 12.8 4.6 4.4L19 6.6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  var CHEV = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m9.5 6.5 5.2 5.5-5.2 5.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>';

  var pop = null;
  var sub = null;
  var keyHandler = null;

  /* ── data ─────────────────────────────────────────────────────────────── */
  function all() {
    return ((window.__cui && window.__cui.personas) || FALLBACK).slice();
  }

  function version(name) {
    var m = String(name).match(/(\d+(?:\.\d+)?)/g);
    if (!m) return [0, 0];
    var p = m[m.length - 1].split(".").map(Number);
    return [p[0] || 0, p[1] || 0];
  }

  function sortTiered(list) {
    return list.sort(function (a, b) {
      var ta = TIER_ORDER[a.tier] === undefined ? 9 : TIER_ORDER[a.tier];
      var tb = TIER_ORDER[b.tier] === undefined ? 9 : TIER_ORDER[b.tier];
      if (ta !== tb) return ta - tb;
      var va = version(a.name), vb = version(b.name);
      return va[0] !== vb[0] ? vb[0] - va[0] : vb[1] - va[1];
    });
  }

  /* Flat list: every model except Mythos is a normal row (the list scrolls).
     Mythos lives only in the "More models" flyout, badged CVP: Defense Access. */
  function split() {
    return {
      main: sortTiered(all().filter(function (p) { return !SUB_ONLY[p.id]; })),
      more: sortTiered(all().filter(function (p) { return !!SUB_ONLY[p.id]; })),
    };
  }

  function currentId() {
    try { return window.__cui.settings.getState().personaId; } catch (e) { return null; }
  }

  function setPersona(id) {
    try {
      window.__cui.settings.getState().set({ personaId: id });
      return true;
    } catch (e) { /* fall through */ }
    try {
      var raw = JSON.parse(localStorage.getItem("bunny-auth") || "{}");
      raw.state = raw.state || {};
      raw.state.personaId = id;
      localStorage.setItem("bunny-auth", JSON.stringify(raw));
      location.reload();
      return true;
    } catch (e) { return false; }
  }

  /* ── effort (shown in the menu, and applied as max_tokens) ────────────── */
  /* Anthropic's default effort per family: Fable high, Opus medium,
     Sonnet high, Haiku medium. Picking a model resets effort to its default. */
  function defaultEffortFor(id) {
    var fam = String(id).split("-")[0];
    return fam === "fable" ? "high" : fam === "opus" ? "medium" : fam === "sonnet" ? "high" : "medium";
  }
  function effort() {
    var id = localStorage.getItem("cui.effort") || defaultEffortFor(currentId() || "");
    for (var i = 0; i < EFFORTS.length; i++) if (EFFORTS[i].id === id) return EFFORTS[i];
    return EFFORTS[0];
  }
  function setEffort(id) {
    localStorage.setItem("cui.effort", id);
    paintChipEffort();
  }

  /* ── markup ───────────────────────────────────────────────────────────── */
  function tag(p) {
    var t = TAGS[p.id] || p.tag;
    return t ? '<span class="cui-tag">' + esc(t) + '</span>' : "";
  }

  function row(p, active) {
    var on = p.id === active;
    return '<button class="cui-row" role="menuitemradio" aria-checked="' + on + '" data-id="' + p.id + '">' +
      '<span class="cui-text"><span class="cui-name">' + esc(p.name) + tag(p) + '</span>' +
      '<span class="cui-desc">' + esc(p.blurb || "") + '</span></span>' +
      '<span class="cui-check">' + (on ? CHECK : "") + '</span></button>';
  }

  function esc(s) {
    return String(s == null ? "" : s).replace(/&/g, "&amp;").replace(/</g, "&lt;")
      .replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  /* ── open / close ─────────────────────────────────────────────────────── */
  function close() {
    if (pop && pop.parentNode) pop.parentNode.removeChild(pop);
    if (sub && sub.parentNode) sub.parentNode.removeChild(sub);
    var scrim = document.querySelector(".cui-scrim");
    if (scrim) scrim.remove();
    pop = null; sub = null;
    if (keyHandler) { document.removeEventListener("keydown", keyHandler, true); keyHandler = null; }
  }

  function open(chip) {
    if (pop) { close(); return; }

    var active = currentId();

    var scrim = document.createElement("div");
    scrim.className = "cui-scrim";
    scrim.addEventListener("mousedown", close);
    document.body.appendChild(scrim);

    pop = document.createElement("div");
    pop.className = "cui-pop";
    pop.setAttribute("role", "menu");
    pop.setAttribute("aria-label", "Model");
    pop.innerHTML =
      '<div class="cui-scroll">' + split().main.map(function (p) { return row(p, active); }).join("") + '</div>' +
      '<div class="cui-foot">' +
      '<div class="cui-sep"></div>' +
      '<button class="cui-more" data-sub="effort"><span>Effort</span>' +
      '<span class="cui-more-val"><span data-effort-label>' + esc(effort().label) + '</span>' + CHEV + '</span></button>' +
      '<div class="cui-sep"></div>' +
      '<button class="cui-more" data-sub="more"><span>More models</span>' +
      '<span class="cui-more-val">' + CHEV + '</span></button></div>';
    document.body.appendChild(pop);

    /* anchored above the chip, right edges aligned */
    var r = chip.getBoundingClientRect();
    var w = pop.offsetWidth;
    var left = Math.min(Math.max(12, r.right - w), window.innerWidth - w - 12);
    pop.style.left = left + "px";
    pop.style.bottom = Math.max(12, window.innerHeight - r.top + 8) + "px";
    pop.style.maxHeight = Math.min(window.innerHeight * .8, Math.max(220, r.top - 14)) + "px";

    var scroller = pop.querySelector(".cui-scroll");
    var checked = pop.querySelector('.cui-row[aria-checked="true"]');
    if (scroller && checked) {
      /* keep the top of the list visible; only nudge when the current model
         sits below the fold */
      var cr = checked.getBoundingClientRect(), sr = scroller.getBoundingClientRect();
      if (cr.bottom > sr.bottom) scroller.scrollTop += cr.bottom - sr.bottom + 4;
      else if (cr.top < sr.top) scroller.scrollTop -= sr.top - cr.top + 4;
      /* land on a row boundary so no row is sliced in half at the edge */
      if (cr.top < sr.top || cr.bottom > sr.bottom) {
        var rowH = checked.offsetHeight || 44;
        scroller.scrollTop = Math.round(scroller.scrollTop / rowH) * rowH;
      }
    }
    (checked || pop.querySelector(".cui-row")).focus({ preventScroll: true });

    pop.addEventListener("click", function (e) {
      var choose = e.target.closest(".cui-row");
      if (choose) {
        e.preventDefault();
        if (setPersona(choose.dataset.id)) { setEffort(defaultEffortFor(choose.dataset.id)); close(); }
        return;
      }
      var more = e.target.closest(".cui-more");
      if (more) { e.preventDefault(); openSub(more); }
    });

    keyHandler = function (e) {
      var list = [].slice.call((sub || pop).querySelectorAll(".cui-row, .cui-more"));
      var i = list.indexOf(document.activeElement);
      if (e.key === "Escape") {
        e.preventDefault(); e.stopPropagation();
        if (sub) { sub.remove(); sub = null; } else { close(); }
      } else if (e.key === "ArrowDown") { e.preventDefault(); (list[i + 1] || list[0]).focus(); }
      else if (e.key === "ArrowUp") { e.preventDefault(); (list[i - 1] || list[list.length - 1]).focus(); }
    };
    document.addEventListener("keydown", keyHandler, true);
  }

  /* ── flyouts ──────────────────────────────────────────────────────────── */
  function openSub(anchor) {
    var kind = anchor.dataset.sub;
    if (sub) { sub.remove(); sub = null; }
    if (anchor.classList.contains("is-open")) {
      anchor.classList.remove("is-open");
      pop.querySelectorAll(".cui-more").forEach(function (b) { b.classList.remove("is-open"); });
      return;
    }
    pop.querySelectorAll(".cui-more").forEach(function (b) { b.classList.remove("is-open"); });
    anchor.classList.add("is-open");

    sub = document.createElement("div");
    sub.className = "cui-sub";
    sub.setAttribute("role", "menu");

    if (kind === "effort") {
      var cur = effort().id;
      sub.innerHTML = EFFORTS.map(function (e2) {
        return '<button class="cui-row" role="menuitemradio" aria-checked="' + (e2.id === cur) + '" data-effort="' + e2.id + '" style="min-height:40px">' +
          '<span class="cui-text"><span class="cui-name">' + esc(e2.label) + '</span></span>' +
          '<span class="cui-check">' + (e2.id === cur ? CHECK : "") + '</span></button>';
      }).join("");
      sub.addEventListener("click", function (e) {
        var b = e.target.closest("[data-effort]");
        if (!b) return;
        e.preventDefault();
        setEffort(b.dataset.effort);
        var label = pop.querySelector("[data-effort-label]");
        if (label) label.textContent = effort().label;
        sub.remove(); sub = null;
        anchor.classList.remove("is-open");
      });
    } else {
      var active = currentId();
      sub.innerHTML = split().more.map(function (p) { return row(p, active); }).join("");
      sub.addEventListener("click", function (e) {
        var b = e.target.closest(".cui-row");
        if (!b) return;
        e.preventDefault();
        if (setPersona(b.dataset.id)) { setEffort(defaultEffortFor(b.dataset.id)); close(); }
      });
    }

    document.body.appendChild(sub);

    var a = anchor.getBoundingClientRect();
    var pr = pop.getBoundingClientRect();
    var w = sub.offsetWidth;
    var left = pr.right + 6;
    if (left + w > window.innerWidth - 10) left = Math.max(10, pr.left - w - 6);
    sub.style.left = left + "px";
    var top = Math.min(Math.max(10, a.top - 8), window.innerHeight - sub.offsetHeight - 10);
    sub.style.top = top + "px";
    sub.querySelector(".cui-row").focus();
  }

  /* ── chip label: "Sonnet 4.6  Low ⌄" ──────────────────────────────────── */
  function paintChipEffort() {
    var chip = document.querySelector('button[title="Change model"]');
    if (!chip || !chip.firstElementChild) return;
    var label = chip.querySelector(".cui-eff");
    if (!label) {
      label = document.createElement("span");
      label.className = "cui-eff";
      chip.firstElementChild.insertAdjacentElement("afterend", label);
    }
    var want = effort().label;
    if (label.textContent !== want) label.textContent = want;
  }

  /* ── effort → max_tokens on the outgoing request ──────────────────────── */
  (function patchFetch() {
    if (window.__cuiFetchPatched) return;
    window.__cuiFetchPatched = true;
    var orig = window.fetch;
    window.fetch = function (input, init) {
      try {
        var url = typeof input === "string" ? input : (input && input.url) || "";
        if (/chat\/completions/.test(url) && init && typeof init.body === "string") {
          var body = JSON.parse(init.body);
          if (Array.isArray(body.messages) && !body.max_tokens) {
            body.max_tokens = effort().cap;
            init = Object.assign({}, init, { body: JSON.stringify(body) });
          }
        }
      } catch (e) { /* never break a request over this */ }
      return orig.call(this, input, init);
    };
  })();

  /* ── wiring ───────────────────────────────────────────────────────────── */
  function isChip(el) {
    return el && el.closest ? el.closest('button[title="Change model"], button[title*="change persona"]') : null;
  }

  function intercept(e) {
    var chip = isChip(e.target);
    if (!chip) return;
    e.preventDefault();
    e.stopPropagation();
    if (e.stopImmediatePropagation) e.stopImmediatePropagation();
    open(chip);
  }

  document.addEventListener("click", intercept, true);
  document.addEventListener("contextmenu", intercept, true);
  document.addEventListener("mousedown", function (e) {
    if (isChip(e.target)) e.stopImmediatePropagation();
  }, true);

  /* a persona saved from an older build may no longer exist */
  function migrate() {
    try {
      var st = window.__cui && window.__cui.settings.getState();
      if (!st) return;
      var ids = all().map(function (p) { return p.id; });
      if (ids.indexOf(st.personaId) === -1) {
        var target = ids.indexOf("sonnet-5-5") >= 0 ? "sonnet-5-5" : ids[0];
        window.__cui.settings.getState().set({ personaId: target });
      }
    } catch (e) { /* noop */ }
  }
  setTimeout(migrate, 400);
  setTimeout(migrate, 1500);

  /* keep the effort word on the chip through React re-renders */
  var mo = new MutationObserver(function () { paintChipEffort(); });
  mo.observe(document.body, { childList: true, subtree: true });
  setInterval(paintChipEffort, 1200);
})();
