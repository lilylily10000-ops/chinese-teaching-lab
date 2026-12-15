/*
 * Fill these three values after deploying the Streamlit apps.
 * Example: "https://your-app-name.streamlit.app"
 * Leave a value empty while the app is not deployed; the homepage then links
 * to the matching deployment instructions instead of a broken app URL.
 */
window.CTL_STREAMLIT_URLS = {
  characterAnalyzer: "https://chinese-teaching-lab-cu4u3bx4cqwxk2gpbzzu9p.streamlit.app/",
  listeningGenerator: "https://chinese-teaching-lab-5it8sdked4k7yshyfmm3wc.streamlit.app/",
  sentenceDiagnosis: "https://chinese-teaching-lab-5ux8vxvc66gcp76bdp4g7v.streamlit.app/"
};

document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("[data-streamlit-app]").forEach((link) => {
    const key = link.dataset.streamlitApp;
    const url = window.CTL_STREAMLIT_URLS[key];
    if (url && /^https:\/\//i.test(url)) {
      link.href = url;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      link.textContent = "開啟工具 →";
      link.setAttribute("aria-label", `在新分頁開啟${link.dataset.appName || "Streamlit 工具"}`);
    } else {
      link.href = `deployment.html#${link.dataset.guideAnchor || "streamlit-apps"}`;
      link.removeAttribute("target");
      link.textContent = "查看部署步驟 →";
    }
  });
});
