/* MapCa AI - future skills page. */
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

    const preferred = window.store.get("mapca:futureCareer") || window.store.get("mapca:roadmapCareer");
    if (preferred && names.indexOf(preferred) !== -1) select.value = preferred;
  }

  function render(result) {
    reveal(el("result"));
    el("careerTitle").textContent = result.career;
    el("overview").textContent = result.overview;

    const groups = { "High Relevance": [], Emerging: [], Foundation: [] };
    (result.skills || []).forEach(function (skill) {
      (groups[skill.group] || (groups[skill.group] = [])).push(skill);
    });

    const headings = {
      "High Relevance": "High relevance now",
      Emerging: "Emerging next",
      Foundation: "Foundational",
    };

    el("groups").innerHTML = Object.keys(headings)
      .filter(function (key) { return (groups[key] || []).length; })
      .map(function (key) {
        const cards = groups[key]
          .map(function (s) {
            return (
              '<div class="card">' +
              '<div class="card-title"><h3 style="margin:0">' + escapeHtml(s.name) + "</h3>" +
              '<span class="badge">' + escapeHtml(s.group) + "</span></div>" +
              '<p class="small muted">' + escapeHtml(s.summary) + "</p>" +
              '<div class="evidence"><strong>Why it matters:</strong> ' + escapeHtml(s.why_it_matters) + "</div>" +
              '<div class="evidence" style="border-color: var(--primary)"><strong>How you strengthen it:</strong> ' +
              escapeHtml(s.how_it_strengthens) + "</div>" +
              "</div>"
            );
          })
          .join("");
        return (
          '<h2 style="margin-top:22px">' + headings[key] + "</h2>" +
          '<div class="grid-2" style="margin-top:14px">' + cards + "</div>"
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
      const result = await window.API.futureSkills(payload);
      window.store.set("mapca:futureCareer", career);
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
