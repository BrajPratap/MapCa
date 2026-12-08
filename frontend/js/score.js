/* Resume Score Calculator: paste text, get an instant score breakdown. */
(function () {
  "use strict";

  document.addEventListener("DOMContentLoaded", function () {
    const textarea = $("#resumeText");
    const errorBox = $("#errorBox");
    const scoreBtn = $("#scoreBtn");
    const demoBtn = $("#demoBtn");
    const progressLabel = $("#progressLabel");

    function updateCount() {
      $("#charCount").textContent = textarea.value.trim().length.toLocaleString() + " characters";
    }
    textarea.addEventListener("input", updateCount);

    demoBtn.addEventListener("click", async function () {
      this.disabled = true;
      const original = this.textContent;
      this.textContent = "Loading…";
      hide(errorBox);
      try {
        const demo = await API.demoResume();
        textarea.value = demo.text;
        updateCount();
        await calculate(demo.text, demo.file_name, true);
      } catch (err) {
        showAlert(errorBox, err.message);
      } finally {
        this.disabled = false;
        this.textContent = original;
      }
    });

    scoreBtn.addEventListener("click", function () {
      const text = textarea.value.trim();
      if (!text) {
        showAlert(errorBox, "Please paste some resume text first.");
        return;
      }
      hide(errorBox);
      calculate(text, "pasted-resume.txt", false);
    });

    async function calculate(text, fileName, isDemo) {
      scoreBtn.disabled = true;
      progressLabel.innerHTML = '<span class="spinner spinner-dark"></span> Scoring…';

      const companyName = $("#companyName").value.trim();
      const targetRole = $("#targetRole").value.trim();

      const payload = { resumeText: text, fileName: fileName || "pasted-resume.txt", isDemo: !!isDemo };
      if (companyName && targetRole) {
        payload.target = { companyName: companyName, targetRole: targetRole };
      }

      try {
        const result = await API.score(payload);
        render(result);
        progressLabel.textContent = "Done.";
      } catch (err) {
        showAlert(errorBox, err.message);
        progressLabel.textContent = "";
      } finally {
        scoreBtn.disabled = false;
      }
    }

    function render(result) {
      const score = result.score || { overall: 0, label: "", categories: [] };
      const ring = $("#scoreRing");
      const numEl = $("#scoreNum").closest(".num") || $("#scoreNum");
      animateScore(ring, numEl, score.overall);
      $("#scoreLabel").textContent = score.label || "—";

      const tone = scoreTone(score.overall);
      $("#scoreLabel").className = "badge badge-" + tone;

      const candidateLine = (result.candidate_name || "Candidate") +
        " · " + (result.skills_count || 0) + " skills detected" +
        (result.top_career ? " · top match: " + result.top_career + " (" + result.top_career_score + "%)" : "");
      $("#candidateLine").textContent = candidateLine;

      $("#categoryList").innerHTML = (score.categories || [])
        .map(function (c) {
          const pct = c.max ? Math.round((c.points / c.max) * 100) : 0;
          return (
            '<div class="cat-row">' +
            '<div><div class="name">' + escapeHtml(c.label) + "</div>" +
            '<div class="small muted">' + escapeHtml(c.explanation || "") + "</div></div>" +
            '<div class="progress"><span style="width:' + pct + '%"></span></div>' +
            '<div class="pts">' + c.points + "/" + c.max + "</div>" +
            "</div>"
          );
        })
        .join("");

      $("#strengthsList").innerHTML = (result.strengths || [])
        .map(function (s) { return "<li>" + escapeHtml(s) + "</li>"; })
        .join("") || "<li>—</li>";

      $("#improvementsList").innerHTML = (result.improvements || [])
        .map(function (i) {
          return "<li><strong>" + escapeHtml(i.title) + "</strong><div class=\"small muted\">" +
            escapeHtml(i.detail) + "</div></li>";
        })
        .join("") || "<li>—</li>";

      reveal($("#results"));

      /* ---- charts (after reveal, so canvases have a real size) ---- */
      if (window.MapCaCharts && window.MapCaCharts.ready) {
        window.MapCaCharts.gauge($("#chartGauge"), score.overall);
        const cats = score.categories || [];
        window.MapCaCharts.bars(
          $("#chartCategories"),
          cats.map(function (c) { return c.label; }),
          cats.map(function (c) { return c.max ? Math.round((c.points / c.max) * 100) : 0; }),
          { max: 100, suffix: "%" }
        );
      }

      $("#results").scrollIntoView({ behavior: "smooth", block: "start" });
    }

    updateCount();
  });
})();
