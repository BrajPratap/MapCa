/* MapCa AI - REST API client (plain fetch, no dependencies). */
(function () {
  "use strict";

  const BASE = "/api";

  async function request(path, options = {}) {
    const response = await fetch(BASE + path, options);
    const contentType = response.headers.get("content-type") || "";
    const body = contentType.includes("application/json")
      ? await response.json()
      : await response.text();

    if (!response.ok) {
      const detail =
        body && typeof body === "object" && body.detail
          ? typeof body.detail === "string"
            ? body.detail
            : JSON.stringify(body.detail)
          : "Request failed (" + response.status + ").";
      throw new Error(detail);
    }
    return body;
  }

  function json(path, payload) {
    return request(path, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
  }

  window.API = {
    health: () => request("/health"),
    careers: () => request("/careers"),
    futureSkillCatalog: () => request("/future-skills/catalog"),
    demoResume: () => request("/demo-resume"),

    uploadResume(file) {
      const form = new FormData();
      form.append("file", file);
      return request("/resumes/upload", { method: "POST", body: form });
    },

    score: (payload) => json("/resumes/score", payload),

    analyze: (payload) => json("/resumes/analyze", payload),
    getAnalysis: (id) => request("/resumes/analysis/" + id),

    roadmap: (payload) => json("/roadmap", payload),
    futureSkills: (payload) => json("/future-skills", payload),
  };
})();
