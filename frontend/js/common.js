/* MapCa AI - shared UI helpers. */
(function () {
  "use strict";

  const STORE = {
    analysis: "mapca:analysis",
    resumeText: "mapca:resumeText",
    resumeName: "mapca:resumeName",
    roadmapCareer: "mapca:roadmapCareer",
    futureCareer: "mapca:futureCareer",
  };

  window.$ = (sel, root = document) => root.querySelector(sel);
  window.$$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

  window.escapeHtml = function (value) {
    return String(value == null ? "" : value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  };

  window.store = {
    saveAnalysis(a) {
      sessionStorage.setItem(STORE.analysis, JSON.stringify(a));
    },
    getAnalysis() {
      try {
        return JSON.parse(sessionStorage.getItem(STORE.analysis) || "null");
      } catch (e) {
        return null;
      }
    },
    saveResume(text, name) {
      sessionStorage.setItem(STORE.resumeText, text);
      sessionStorage.setItem(STORE.resumeName, name || "resume.txt");
    },
    getResume() {
      return {
        text: sessionStorage.getItem(STORE.resumeText) || "",
        name: sessionStorage.getItem(STORE.resumeName) || "resume.txt",
      };
    },
    set(key, value) {
      sessionStorage.setItem(key, value);
    },
    get(key) {
      return sessionStorage.getItem(key);
    },
    clear() {
      Object.values(STORE).forEach((k) => sessionStorage.removeItem(k));
    },
  };

  window.showAlert = function (el, message, kind = "danger") {
    if (!el) return;
    el.className = "alert alert-" + kind;
    el.textContent = message;
    el.classList.remove("hidden");
  };

  window.hide = (el) => el && el.classList.add("hidden");
  window.reveal = (el) => el && el.classList.remove("hidden");

  window.matchTone = function (label) {
    return { "Strong Match": "success", "Good Match": "success", "Potential Match": "warn" }[label] || "danger";
  };

  window.scoreTone = function (score) {
    if (score >= 80) return "success";
    if (score >= 60) return "primary";
    if (score >= 40) return "warn";
    return "danger";
  };

  /* Animate a circular score ring + its number from 0 -> target (easeOutCubic). */
  window.animateScore = function (ring, numEl, target) {
    if (!ring || !numEl) return;
    const targetScore = Math.max(0, Math.min(100, target || 0));
    const duration = 1300;
    const start = performance.now();
    ring.style.setProperty("--pct", 0);
    numEl.innerHTML = "0<small>/100</small>";

    function frame(now) {
      const elapsed = now - start;
      const t = Math.min(1, elapsed / duration);
      const eased = 1 - Math.pow(1 - t, 3);
      const value = Math.round(eased * targetScore);
      ring.style.setProperty("--pct", value);
      numEl.innerHTML = value + "<small>/100</small>";
      if (t < 1) requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
  };

  window.fmtDate = function (iso) {
    try {
      return new Date(iso).toLocaleString(undefined, {
        dateStyle: "medium",
        timeStyle: "short",
      });
    } catch (e) {
      return iso;
    }
  };

  window.greeting = function () {
    const hour = new Date().getHours();
    if (hour < 12) return "Good morning";
    if (hour < 18) return "Good afternoon";
    return "Good evening";
  };

  /* Mark the current nav item as active. */
  document.addEventListener("DOMContentLoaded", function () {
    // Inject the Tools hub link into every page's nav (keeps HTML in sync).
    const nav = document.querySelector(".nav");
    if (nav && !nav.querySelector('a[href="/tools.html"]')) {
      const tools = document.createElement("a");
      tools.href = "/tools.html";
      tools.textContent = "Tools";
      const home = nav.querySelector('a[href="/"]');
      if (home && home.nextSibling) {
        nav.insertBefore(tools, home.nextSibling);
      } else {
        nav.insertBefore(tools, nav.firstChild);
      }
    }

    // Inject the Score Calculator link into every page's nav (keeps HTML in sync).
    if (nav && !nav.querySelector('a[href="/score.html"]')) {
      const link = document.createElement("a");
      link.href = "/score.html";
      link.textContent = "Score Calculator";
      const analyze = nav.querySelector('a[href="/upload.html"]');
      if (analyze && analyze.nextSibling) {
        nav.insertBefore(link, analyze.nextSibling);
      } else {
        nav.appendChild(link);
      }
    }

    const here = location.pathname.replace(/\/index\.html$/, "/").replace(/\/$/, "") || "/index.html";
    $$(".nav a").forEach((link) => {
      const href = link.getAttribute("href");
      const target = href.replace(/\/$/, "") || "/index.html";
      if (target === here || (here === "/" && target === "/index.html") || (here === "/index.html" && target === "/index.html")) {
        link.classList.add("active");
      }
    });

    // Guard pages that need an analysis. A `?id=` deep link loads it from the API instead.
    const requires = document.body.getAttribute("data-requires-analysis");
    const hasIdParam = new URLSearchParams(location.search).has("id");
    if (requires && !window.store.getAnalysis() && !hasIdParam) {
      location.replace("/upload.html?next=" + encodeURIComponent(requires));
    }
  });
})();
