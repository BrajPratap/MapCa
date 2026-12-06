/* MapCa AI - Chart.js helpers for the dark theme.
 *
 * Every function is a no-op if Chart.js failed to load, so pages still work
 * without it. Charts are destroyed before re-rendering to avoid leaks.
 */
(function () {
  "use strict";

  if (typeof window.Chart === "undefined") {
    window.MapCaCharts = { ready: false };
    return;
  }

  var C = window.Chart;

  /* Theme defaults so charts blend with the dark surfaces. */
  C.defaults.color = "#94a3b8";
  C.defaults.font.family = "Manrope, -apple-system, 'Segoe UI', Roboto, sans-serif";
  C.defaults.font.size = 12;
  C.defaults.borderColor = "rgba(148, 163, 184, 0.16)";

  var COLORS = {
    primary: "#2563eb",
    accent: "#38bdf8",
    cyan: "#22d3ee",
    success: "#22c55e",
    warn: "#f59e0b",
    danger: "#ef4444",
    muted: "#64748b",
    track: "rgba(148, 163, 184, 0.12)",
  };

  var EVIDENCE_COLORS = {
    Strong: COLORS.success,
    Intermediate: COLORS.accent,
    Developing: COLORS.warn,
    Foundational: COLORS.muted,
  };

  function tone(value) {
    if (value >= 80) return COLORS.success;
    if (value >= 60) return COLORS.cyan;
    if (value >= 40) return COLORS.warn;
    return COLORS.danger;
  }

  function ctx(canvas) {
    var existing = C.getChart(canvas);
    if (existing) existing.destroy();
    return canvas.getContext("2d");
  }

  /* Circular gauge for a 0-100 value. */
  function gauge(canvas, value) {
    var v = Math.max(0, Math.min(100, Number(value) || 0));
    new C(ctx(canvas), {
      type: "doughnut",
      data: {
        labels: ["Score", "Remaining"],
        datasets: [{
          data: [v, 100 - v],
          backgroundColor: [tone(v), COLORS.track],
          borderWidth: 0,
          hoverOffset: 0,
        }],
      },
      options: {
        cutout: "74%",
        responsive: true,
        maintainAspectRatio: false,
        rotation: -90,
        circumference: 360,
        plugins: { legend: { display: false }, tooltip: { enabled: false } },
      },
    });
  }

  /* Horizontal bars, one row per label. */
  function bars(canvas, labels, values, opts) {
    opts = opts || {};
    var data = values.map(function (x) { return Number(x) || 0; });
    new C(ctx(canvas), {
      type: "bar",
      data: {
        labels: labels,
        datasets: [{
          data: data,
          backgroundColor: opts.colors || data.map(tone),
          borderRadius: 6,
          borderSkipped: false,
          barThickness: opts.thickness || undefined,
        }],
      },
      options: {
        indexAxis: "y",
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          x: { beginAtZero: true, max: opts.max || 100, grid: { color: COLORS.track }, ticks: { display: false } },
          y: { grid: { display: false }, ticks: { color: "#cbd5e1" } },
        },
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: {
              label: function (c) { return " " + c.parsed.x + (opts.suffix || ""); },
            },
          },
        },
      },
    });
  }

  /* Radar for multi-factor alignment (values are 0-100). */
  function radar(canvas, labels, values) {
    new C(ctx(canvas), {
      type: "radar",
      data: {
        labels: labels,
        datasets: [{
          label: "Alignment",
          data: values.map(function (x) { return Number(x) || 0; }),
          backgroundColor: "rgba(37, 99, 235, 0.25)",
          borderColor: COLORS.accent,
          pointBackgroundColor: COLORS.cyan,
          pointBorderColor: COLORS.cyan,
          borderWidth: 2,
        }],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          r: {
            beginAtZero: true,
            max: 100,
            grid: { color: COLORS.track },
            angleLines: { color: COLORS.track },
            pointLabels: { color: "#cbd5e1", font: { size: 11 } },
            ticks: { display: false, stepSize: 25 },
          },
        },
        plugins: { legend: { display: false } },
      },
    });
  }

  /* Donut with a fixed palette keyed by label (used for evidence levels). */
  function donut(canvas, labels, values, colorMap) {
    var colors = labels.map(function (l) { return (colorMap && colorMap[l]) || COLORS.primary; });
    new C(ctx(canvas), {
      type: "doughnut",
      data: {
        labels: labels,
        datasets: [{
          data: values.map(function (x) { return Number(x) || 0; }),
          backgroundColor: colors,
          borderWidth: 0,
        }],
      },
      options: {
        cutout: "62%",
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { position: "bottom", labels: { boxWidth: 12, boxHeight: 12, padding: 12 } },
        },
      },
    });
  }

  window.MapCaCharts = {
    ready: true,
    colors: COLORS,
    evidenceColors: EVIDENCE_COLORS,
    tone: tone,
    gauge: gauge,
    bars: bars,
    radar: radar,
    donut: donut,
  };
})();
