/* Home page: NLP status banner, demo shortcut, career dataset preview. */
(function () {
  "use strict";

  document.addEventListener("DOMContentLoaded", async function () {
    // --- NLP pipeline status ------------------------------------------------
    const statusEl = $("#nlpStatus");
    try {
      const health = await API.health();
      const nlp = health.nlp || {};
      const active = [];
      if (nlp.nltk) active.push("NLTK");
      if (nlp.spacy) active.push("spaCy");
      if (nlp.sklearn) active.push("scikit-learn");
      if (nlp.embeddings) active.push("Sentence-Transformers");
      statusEl.innerHTML =
        active.length >= 3
          ? "NLP pipeline ready: <strong>" + active.join(" · ") + "</strong>"
          : "Basic NLP active (regex + sklearn fallbacks). Optional models still loading: <strong>" +
            active.join(" · ") +
            "</strong>";
    } catch (error) {
      statusEl.textContent = "Backend not reachable: " + error.message;
    }

    // --- demo shortcut ------------------------------------------------------
    $("#demoBtn").addEventListener("click", async function () {
      const btn = this;
      const original = btn.textContent;
      btn.disabled = true;
      btn.textContent = "Loading demo…";
      try {
        const demo = await API.demoResume();
        store.saveResume(demo.text, demo.file_name);
        location.href = "/analysis.html?demo=1";
      } catch (error) {
        btn.textContent = original;
        btn.disabled = false;
        alert(error.message);
      }
    });

    // --- career dataset preview --------------------------------------------
    const grid = $("#careerGrid");
    try {
      const careers = await API.careers();
      $("#careerCount").textContent = careers.length + " careers";
      grid.innerHTML = careers
        .slice(0, 6)
        .map(
          (c) => `
          <div class="card">
            <h3>${escapeHtml(c.name)}</h3>
            <p class="muted small">${escapeHtml(c.description)}</p>
            <div style="margin-top: 10px">
              ${(c.core_skills || [])
                .slice(0, 3)
                .map((s) => `<span class="skill-chip">${escapeHtml(s)}</span>`)
                .join("")}
            </div>
          </div>`
        )
        .join("");
    } catch (error) {
      grid.innerHTML = `<div class="alert alert-danger">Could not load careers: ${escapeHtml(error.message)}</div>`;
    }
  });
})();
