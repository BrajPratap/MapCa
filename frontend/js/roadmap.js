/* MapCa AI - learning roadmap page. */
(function () {
  "use strict";

  const el = function (id) { return document.getElementById(id); };
  let analysis = null;

  function populateCareers(careers) {
    const select = el("careerSelect");
    const names = [];
    (analysis.career_matches || []).forEach(function (m) {
      if (names.indexOf(m.career) === -1) names.push(m.career);
    });
    (careers || []).forEach(function (c) {
      if (names.indexOf(c.name) === -1) names.push(c.name);
    });

    select.innerHTML = names
      .map(function (name) {
        return '<option value="' + escapeHtml(name) + '">' + escapeHtml(name) + "</option>";
      })
      .join("");

    const preferred = window.store.get("mapca:roadmapCareer");
    if (preferred && names.indexOf(preferred) !== -1) select.value = preferred;
  }

  function render(result) {
    reveal(el("result"));
    el("careerTitle").textContent = result.career;
    el("timeframeBadge").textContent = result.timeframe;
    el("readinessBar").style.width = result.readiness + "%";
    el("readinessValue").textContent = result.readiness;
    el("roadmapSummary").textContent = result.summary;

    const phases = result.phases || [];
    el("phaseCount").textContent = phases.length + " phases";
    el("phases").innerHTML = phases
      .map(function (phase) {
        const block = function (title, items) {
          if (!items || !items.length) return "";
          return (
            '<div style="margin-top:10px"><strong class="small">' + title + "</strong>" +
            '<ul class="clean-list">' +
            items.map(function (i) { return "<li>" + escapeHtml(i) + "</li>"; }).join("") +
            "</ul></div>"
          );
        };
        return (
          '<div class="phase" style="margin-bottom:26px">' +
          '<span class="dot">' + phase.number + "</span>" +
          '<div class="row-between"><strong>' + escapeHtml(phase.title) + "</strong>" +
          '<span class="badge">' + escapeHtml(phase.duration) + "</span></div>" +
          '<div class="small muted" style="margin-top:4px">' + escapeHtml(phase.goal) + "</div>" +
          block("Learn", phase.learn) +
          block("Build", phase.build) +
          '<div class="evidence"><strong>Outcome:</strong> ' + escapeHtml(phase.outcome) + "</div>" +
          "</div>"
        );
      })
      .join("");
  }

  async function generate() {
    const career = el("careerSelect").value;
    if (!career) return;
    hide(el("errorBox"));
    reveal(el("loadingBox"));
    hide(el("result"));
    el("generateBtn").disabled = true;

    try {
      const payload = { career: career };
      if (analysis.analysis_id) payload.analysisId = analysis.analysis_id;
      else payload.analysis = analysis;
      const result = await window.API.roadmap(payload);
      window.store.set("mapca:roadmapCareer", career);
      render(result);
    } catch (err) {
      showAlert(el("errorBox"), err.message);
    } finally {
      hide(el("loadingBox"));
      el("generateBtn").disabled = false;
    }
  }

  document.addEventListener("DOMContentLoaded", async function () {
    analysis = window.store.getAnalysis();
    if (!analysis) return;

    let careers = [];
    try {
      careers = await window.API.careers();
    } catch (err) {
      /* the match list still gives us options */
    }
    populateCareers(careers);
    el("generateBtn").addEventListener("click", generate);
    generate();
  });
})();
