/* Upload page: file parsing, paste, and starting an analysis. */
(function () {
  "use strict";

  document.addEventListener("DOMContentLoaded", function () {
    const dropzone = $("#dropzone");
    const fileInput = $("#fileInput");
    const textarea = $("#resumeText");
    const errorBox = $("#errorBox");
    const analyzeBtn = $("#analyzeBtn");
    const progressLabel = $("#progressLabel");

    function updateCount() {
      $("#charCount").textContent = textarea.value.trim().length.toLocaleString() + " characters";
    }

    async function handleFile(file) {
      if (!file) return;
      hide(errorBox);
      $("#fileNameLabel").textContent = "Parsing " + file.name + "…";
      try {
        const parsed = await API.uploadResume(file);
        textarea.value = parsed.text;
        store.saveResume(parsed.text, parsed.file_name);
        $("#fileNameLabel").textContent = "Loaded " + parsed.file_name + " (" + parsed.char_count + " chars)";
        updateCount();
      } catch (error) {
        $("#fileNameLabel").textContent = "";
        showAlert(errorBox, error.message);
      }
    }

    textarea.addEventListener("input", function () {
      updateCount();
      if (textarea.value.trim()) store.saveResume(textarea.value, "pasted-resume.txt");
    });

    $("#browseBtn").addEventListener("click", (e) => {
      e.stopPropagation();
      fileInput.click();
    });
    dropzone.addEventListener("click", () => fileInput.click());
    fileInput.addEventListener("change", () => handleFile(fileInput.files[0]));

    ["dragenter", "dragover"].forEach((evt) =>
      dropzone.addEventListener(evt, (e) => {
        e.preventDefault();
        dropzone.classList.add("dragover");
      })
    );
    ["dragleave", "drop"].forEach((evt) =>
      dropzone.addEventListener(evt, (e) => {
        e.preventDefault();
        dropzone.classList.remove("dragover");
      })
    );
    dropzone.addEventListener("drop", (e) => {
      const file = e.dataTransfer && e.dataTransfer.files[0];
      handleFile(file);
    });

    // --- demo ---------------------------------------------------------------
    $("#demoBtn").addEventListener("click", async function () {
      this.disabled = true;
      this.textContent = "Loading…";
      try {
        const demo = await API.demoResume();
        textarea.value = demo.text;
        store.saveResume(demo.text, demo.file_name);
        $("#fileNameLabel").textContent = "Demo data loaded";
        updateCount();
        await runAnalysis(demo.file_name, true);
      } catch (error) {
        showAlert(errorBox, error.message);
        this.disabled = false;
        this.textContent = "Use demo resume";
      }
    });

    analyzeBtn.addEventListener("click", () => runAnalysis(null, false));

    async function runAnalysis(fileName, isDemo) {
      hide(errorBox);
      const text = textarea.value.trim();
      if (!text) {
        showAlert(errorBox, "Please provide some resume text or upload a file.");
        return;
      }

      const target = {
        companyName: $("#companyName").value.trim(),
        targetRole: $("#targetRole").value.trim(),
        companyWebsite: $("#companyWebsite").value.trim(),
        jobDescription: $("#jobDescription").value.trim(),
        jobPostingUrl: $("#jobPostingUrl").value.trim(),
        useGoogleSearch: $("#useGoogleSearch").checked,
      };

      analyzeBtn.disabled = true;
      progressLabel.innerHTML = '<span class="spinner spinner-dark"></span> Running the NLP pipeline…';

      try {
        const payload = {
          resumeText: text,
          fileName: fileName || "pasted-resume.txt",
          isDemo: !!isDemo,
        };
        if (target.companyName && target.targetRole) payload.target = target;

        const analysis = await API.analyze(payload);
        store.saveAnalysis(analysis);
        progressLabel.textContent = "Done. Opening your report…";
        const next = new URLSearchParams(location.search).get("next");
        location.href = next || "/analysis.html";
      } catch (error) {
        showAlert(errorBox, error.message);
        analyzeBtn.disabled = false;
        progressLabel.textContent = "";
      }
    }

    // Prefill from a previous session.
    const saved = store.getResume();
    if (saved.text) {
      textarea.value = saved.text;
      $("#fileNameLabel").textContent = saved.name;
    }
    updateCount();
  });
})();
