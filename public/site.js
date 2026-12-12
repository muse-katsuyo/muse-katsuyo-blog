(function () {
  "use strict";

  // Copy buttons on code blocks and example-prompt blockquotes
  document.querySelectorAll("pre, blockquote").forEach(function (el) {
    var code = el.querySelector("code");
    var text = code ? code.innerText : el.innerText;
    var btn = document.createElement("button");
    btn.type = "button";
    btn.className = "copy-btn";
    btn.textContent = "コピー";
    btn.addEventListener("click", function () {
      function done() {
        btn.textContent = "コピーしました";
        setTimeout(function () { btn.textContent = "コピー"; }, 1500);
      }
      function fallback() {
        var ta = document.createElement("textarea");
        ta.value = text;
        document.body.appendChild(ta);
        ta.select();
        try { document.execCommand("copy"); done(); } catch (e) { /* ignore */ }
        document.body.removeChild(ta);
      }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(done, fallback);
      } else {
        fallback();
      }
    });
    el.appendChild(btn);
  });

  // Font size toggle (persisted)
  var root = document.documentElement;
  var sizeBtns = document.querySelectorAll("[data-font-size]");
  function syncSize() {
    var large = root.classList.contains("font-large");
    sizeBtns.forEach(function (b) {
      b.setAttribute("aria-pressed", String((b.dataset.fontSize === "large") === large));
    });
  }
  try {
    if (localStorage.getItem("muse-katsuyo-font") === "large") {
      root.classList.add("font-large");
    }
  } catch (e) { /* ignore */ }
  sizeBtns.forEach(function (btn) {
    btn.addEventListener("click", function () {
      root.classList.toggle("font-large", btn.dataset.fontSize === "large");
      try { localStorage.setItem("muse-katsuyo-font", btn.dataset.fontSize); } catch (e) { /* ignore */ }
      syncSize();
    });
  });
  syncSize();

  // Back to top
  var topBtn = document.getElementById("back-to-top");
  if (topBtn) {
    var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    function onScroll() {
      topBtn.classList.toggle("visible", window.scrollY > 600);
    }
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
    topBtn.addEventListener("click", function () {
      window.scrollTo({ top: 0, behavior: reduce ? "auto" : "smooth" });
    });
  }
})();

// Pageview counter: sends only the page path (no cookies, no identifiers).
(function () {
  try {
    var url = "https://sns-widget.pixia-support.workers.dev/blog-pv/xNpxC_lw3N6V_j303P-RLWfz";
    var body = JSON.stringify({ path: location.pathname });
    if (navigator.sendBeacon) {
      navigator.sendBeacon(url, new Blob([body], { type: "application/json" }));
    } else {
      fetch(url, { method: "POST", body: body, headers: { "Content-Type": "application/json" }, keepalive: true });
    }
  } catch (e) { /* ignore */ }
})();
