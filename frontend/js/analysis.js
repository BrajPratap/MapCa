/* MapCa AI - resume report page. */
(function () {
  "use strict";

  const FACTOR_LABELS = {
    technical: "Technical alignment",
    experience: "Experience alignment",
    projects: "Project alignment",
    education: "Education alignment",
    soft_skills: "Soft skills",
    tools_domain: "Tools/domain skills",
  };

  function el(id) {
    return document.getElementById(id);
  }

  function showReport(analysis) {
    hide(el("loadingBox"));
    reveal(el("report"));

    if (analysis.is_demo) {
      el("demoTag").textContent = "Demo data";
    }
    const name = (analysis.candidate && analysis.candidate.name) || "Candidate";
    el("reportTitle").textContent = name + "'s resume report";
    el("reportMeta").textContent =
      "Source: " + analysis.file_name + " · analyzed " + fmtDate(analysis.analyzed_at);

    /* ---- score ---- */
    const score = analysis.score || { overall: 0, label: "", categories: [] };
    el("scoreLabel").textContent = score.label || "—";
    const tone = scoreTone(score.overall);
    el("scoreLabel").className = "badge badge-" + tone;
    el("scoreSummary").textContent =
      "A transparent 100-point total across seven weighted evidence categories.";

    animateScore(el("scoreRing"), el("scoreNum"), score.overall);

    el("statSkills").textContent = (analysis.skills || []).length;
    const top = (analysis.career_matches || [])[0];
    el("statTopCareer").textContent = top ? top.career : "—";
    el("statEngine").textContent = analysis.engine || "—";

    /* ---- categories ---- */
    el("scoreCategories").innerHTML = (score.categories || [])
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

    /* ---- candidate profile ---- */
    const c = analysis.candidate || {};
    const sections = [
      ["Education", c.education],
      ["Experience", c.experience],
      ["Projects", c.projects],
      ["Certifications", c.certifications],
      ["Achievements", c.achievements],
    ];
    el("candidateProfile").innerHTML = sections
      .map(function (pair) {
        const items = pair[1] || [];
        const body = items.length
          ? '<ul class="clean-list">' +
            items.map(function (t) {
              return "<li>" + escapeHtml(t) + "</li>";
            }).join("") +
            "</ul>"
          : '<p class="muted small">None detected.</p>';
        return '<div style="margin-bottom: 14px"><strong class="small">' + pair[0] + "</strong>" + body + "</div>";
      })
      .join("");

    const detected = (analysis.nlp && analysis.nlp.sections_detected) || 0;
    el("sectionBadge").textContent = detected + "/6 sections";

    /* ---- skills ---- */
    const skills = analysis.skills || [];
    el("skillCount").textContent = skills.length + " skills";
    if (!skills.length) {
      el("skillsList").innerHTML = '<p class="muted small">No skills detected from the resume text.</p>';
    } else {
      const groups = {};
      skills.forEach(function (s) {
        (groups[s.category] = groups[s.category] || []).push(s);
      });
      el("skillsList").innerHTML = Object.keys(groups)
        .map(function (cat) {
          return (
            "<div style=\"margin-bottom:14px\"><strong class=\"small\">" + escapeHtml(cat) + "</strong><div style=\"margin-top:8px\">" +
            groups[cat].map(function (s) {
              return '<span class="skill-chip evidence-' + escapeHtml(s.evidence_level) + '" title="' +
                escapeHtml(s.evidence) + '">' + escapeHtml(s.name) + "</span>";
            }).join("") +
            "</div></div>"
          );
        })
        .join("");
    }

    /* ---- strengths / improvements ---- */
    el("strengthsList").innerHTML = (analysis.strengths || [])
      .map(function (s) { return "<li>" + escapeHtml(s) + "</li>"; })
      .join("") || "<li>—</li>";

    el("improvementsList").innerHTML = (analysis.improvements || [])
      .map(function (i) {
        return "<li><strong>" + escapeHtml(i.title) + "</strong><div class=\"small muted\">" +
          escapeHtml(i.detail) + "</div></li>";
      })
      .join("") || "<li>—</li>";

    /* ---- recommended actions ---- */
    el("recommendedActionsList").innerHTML = (analysis.recommended_actions || [])
      .map(function (a) { return "<li>" + escapeHtml(a) + "</li>"; })
      .join("") || "<li>—</li>";

    /* ---- career matches ---- */
    const matches = analysis.career_matches || [];
    const store = window.store;
    el("careerMatches").innerHTML = matches
      .map(function (m, index) {
        const factors = m.factors || {};
        const rows = Object.keys(FACTOR_LABELS)
          .map(function (key) {
            const value = factors[key] == null ? 0 : factors[key];
            return (
              '<div class="cat-row" style="grid-template-columns: 130px 1fr 42px">' +
              '<div class="name">' + FACTOR_LABELS[key] + "</div>" +
              '<div class="progress"><span style="width:' + value + '%"></span></div>' +
              '<div class="pts">' + value + "</div>" +
              "</div>"
            );
          })
          .join("");
        const why = (m.why || [])
          .map(function (w) { return "<li>" + escapeHtml(w) + "</li>"; })
          .join("");
        const missing = (m.missing_skills || []).length
          ? (m.missing_skills || []).map(function (s) {
              return '<span class="skill-chip">' + escapeHtml(s) + "</span>";
            }).join("")
          : '<span class="muted small">No core gaps detected.</span>';

        return (
          '<div class="match-card' + (index === 0 ? " top" : "") + '">' +
          '<div class="row-between"><strong>' + escapeHtml(m.career) + "</strong>" +
          '<span class="badge badge-' + matchTone(m.match_label) + '">' + escapeHtml(m.match_label) + "</span></div>" +
          '<div class="meter" style="margin:10px 0"><div class="progress"><span style="width:' + m.match_score + '%"></span></div>' +
          '<span class="value">' + m.match_score + "</span></div>" +
          rows +
          (why ? '<ul class="clean-list" style="margin-top:10px">' + why + "</ul>" : "") +
          '<div class="evidence">' + escapeHtml(m.strongest_evidence || "") + "</div>" +
          '<div style="margin-top:12px"><strong class="small">Missing skills</strong><div style="margin-top:8px">' + missing + "</div></div>" +
          '<button class="btn btn-primary btn-block" style="margin-top:14px" data-career="' + escapeHtml(m.career) + '">Plan this career</button>' +
          "</div>"
        );
      })
      .join("");

    Array.prototype.forEach.call(el("careerMatches").querySelectorAll("[data-career]"), function (btn) {
      btn.addEventListener("click", function () {
        store.set("mapca:roadmapCareer", btn.getAttribute("data-career"));
        location.href = "/roadmap.html";
      });
    });

    /* ---- gaps ---- */
    const gaps = analysis.skill_gaps || [];
    el("gapCareer").textContent = top ? top.career : "your top match";
    el("gapsList").innerHTML = gaps.length
      ? gaps.map(function (g) {
          const tone = g.priority === "High" ? "danger" : g.priority === "Medium" ? "warn" : "primary";
          return (
            '<div style="padding:12px 0;border-bottom:1px dashed var(--border)">' +
            '<div class="row-between"><strong>' + escapeHtml(g.skill) + "</strong>" +
            '<span class="badge badge-' + tone + '">' + escapeHtml(g.priority) + "</span></div>" +
            '<div class="small muted" style="margin-top:4px">' + escapeHtml(g.why) + "</div>" +
            '<div class="small" style="margin-top:6px"><strong>Next step:</strong> ' + escapeHtml(g.recommended_action) + "</div>" +
            "</div>"
          );
        }).join("")
      : '<p class="muted small">No priority gaps — your evidence covers the core skills well.</p>';

    /* ---- target job fit ---- */
    if (analysis.target_job_fit) {
      reveal(el("jobFitSection"));
      renderJobFit(analysis.target_job_fit);
    }

    /* ---- nlp detail ---- */
    const nlp = analysis.nlp || {};
    const backends = nlp.backends || {};
    const tiles = [
      ["Sentences parsed", nlp.sentences == null ? "—" : nlp.sentences],
      ["Content terms", nlp.content_terms == null ? "—" : nlp.content_terms],
      ["Sections detected", (nlp.sections_detected == null ? "—" : nlp.sections_detected) + "/6"],
      ["NLTK", backends.nltk ? "ready" : "fallback"],
      ["spaCy", backends.spacy ? "ready" : "fallback"],
      ["scikit-learn", backends.sklearn ? "ready" : "fallback"],
      ["Sentence-Transformers", backends.embeddings ? "ready" : "fallback"],
      ["spaCy model", backends.spaCy_model || "—"],
    ];
    el("nlpDetail").innerHTML = tiles
      .map(function (t) {
        return '<div class="tile"><div class="k">' + escapeHtml(t[0]) + '</div><div class="v" style="font-size:1rem">' +
          escapeHtml(t[1]) + "</div></div>";
      })
      .join("");

    renderCharts(analysis);
  }

  function renderCharts(analysis) {
    const charts = window.MapCaCharts;
    if (!charts || !charts.ready) {
      const card = el("chartsCard");
      if (card) card.classList.add("hidden");
      return;
    }

    const cats = (analysis.score && analysis.score.categories) || [];
    charts.bars(
      el("chartCategories"),
      cats.map(function (c) { return c.label; }),
      cats.map(function (c) { return c.max ? Math.round((c.points / c.max) * 100) : 0; }),
      { max: 100, suffix: "%" }
    );

    const levels = { Strong: 0, Intermediate: 0, Developing: 0, Foundational: 0 };
    (analysis.skills || []).forEach(function (s) {
      if (levels[s.evidence_level] != null) levels[s.evidence_level] += 1;
    });
    const levelLabels = Object.keys(levels).filter(function (k) { return levels[k] > 0; });
    if (levelLabels.length) {
      charts.donut(
        el("chartEvidence"),
        levelLabels,
        levelLabels.map(function (k) { return levels[k]; }),
        charts.evidenceColors
      );
    }

    const matches = (analysis.career_matches || []).slice(0, 6);
    if (matches.length) {
      charts.bars(
        el("chartCareers"),
        matches.map(function (m) { return m.career; }),
        matches.map(function (m) { return m.match_score; }),
        { max: 100, suffix: "%" }
      );
    }

    const top = (analysis.career_matches || [])[0];
    if (top) {
      const keys = Object.keys(FACTOR_LABELS);
      charts.radar(
        el("chartFactors"),
        keys.map(function (k) { return FACTOR_LABELS[k]; }),
        keys.map(function (k) {
          return top.factors && top.factors[k] != null ? top.factors[k] : 0;
        })
      );
    }
  }

  function renderJobFit(fit) {
    const list = function (title, items, cls) {
      const body = (items || []).length
        ? '<ul class="clean-list">' + items.map(function (i) {
            return "<li>" + escapeHtml(i) + "</li>";
          }).join("") + "</ul>"
        : '<p class="muted small">None.</p>';
      return '<div style="margin-bottom:16px"><strong class="small ' + (cls || "") + '">' + title + "</strong>" + body + "</div>";
    };
    const chips = function (items) {
      return (items || []).length
        ? items.map(function (s) { return '<span class="skill-chip">' + escapeHtml(s) + "</span>"; }).join("")
        : '<span class="muted small">None.</span>';
    };

    el("jobFit").innerHTML =
      '<div class="grid-3" style="margin-bottom:16px">' +
        '<div class="tile"><div class="k">Overall match</div><div class="v">' + fit.overall_match_score + "</div></div>" +
        '<div class="tile"><div class="k">Resume quality</div><div class="v">' + fit.resume_quality_score + "</div></div>" +
        '<div class="tile"><div class="k">Competitiveness</div><div class="v" style="font-size:1.1rem">' + escapeHtml(fit.competitiveness) + "</div></div>" +
      "</div>" +
      '<div class="row" style="margin-bottom:16px"><span class="badge badge-primary">' + escapeHtml(fit.company_name) + "</span>" +
        '<span class="badge">' + escapeHtml(fit.target_role) + "</span>" +
        '<span class="badge">Confidence: ' + escapeHtml(fit.confidence_level) + "</span></div>" +
      '<p class="muted small">' + escapeHtml(fit.company_overview) + "</p>" +
      (fit.open_positions && fit.open_positions.length
        ? '<div style="margin-bottom:16px"><strong class="small">Open positions detected</strong><div style="margin-top:8px">' + chips(fit.open_positions) + "</div></div>"
        : "") +
      '<div style="margin-bottom:16px"><strong class="small">Matched skills</strong><div style="margin-top:8px">' + chips(fit.matched_skills) + "</div></div>" +
      '<div style="margin-bottom:16px"><strong class="small">Partial match</strong><div style="margin-top:8px">' + chips(fit.partial_match_skills) + "</div></div>" +
      '<div style="margin-bottom:16px"><strong class="small">Missing skills</strong><div style="margin-top:8px">' + chips(fit.missing_skills) + "</div></div>" +
      '<div class="grid-2">' +
        "<div>" + list("Strengths", fit.strengths) + list("Weaknesses", fit.weaknesses) + "</div>" +
        "<div>" + list("Role requirements", fit.role_requirements) + list("Recommendations", fit.recommendations) + "</div>" +
      "</div>" +
      list("Likely interview questions", fit.interview_questions) +
      list("Public hiring observations", fit.public_hiring_observations) +
      (fit.sources && fit.sources.length
        ? '<div style="margin-bottom:16px"><strong class="small">Sources</strong><ul class="clean-list">' +
            fit.sources.map(function (s) {
              return '<li><a href="' + escapeHtml(s.url) + '" target="_blank" rel="noopener">' + escapeHtml(s.title) + '</a></li>';
            }).join("") + "</ul></div>"
        : "") +
      '<div class="alert alert-warn small">' + escapeHtml(fit.disclaimer) + "</div>";
  }

  document.addEventListener("DOMContentLoaded", async function () {
    const params = new URLSearchParams(location.search);
    const id = params.get("id");
    let analysis = window.store.getAnalysis();

    if (id) {
      try {
        analysis = await window.API.getAnalysis(id);
        window.store.saveAnalysis(analysis);
      } catch (err) {
        /* fall back to whatever is in session storage */
      }
    }

    if (!analysis) {
      hide(el("loadingBox"));
      reveal(el("emptyBox"));
      return;
    }
    try {
      showReport(analysis);
    } catch (err) {
      hide(el("loadingBox"));
      reveal(el("report"));
      showAlert(el("emptyBox"), "Could not render the report: " + err.message);
      reveal(el("emptyBox"));
    }
  });
})();
