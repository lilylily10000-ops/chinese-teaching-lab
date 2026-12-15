/* Shared navigation and workspace identity for all HTML tools. */
(function () {
  "use strict";

  const header = document.querySelector(".tool-header, .lookup-header");
  if (!header) return;

  if (!header.querySelector(".platform-nav")) {
    const nav = document.createElement("nav");
    nav.className = "platform-nav";
    nav.setAttribute("aria-label", "切換平台工具");
    nav.innerHTML = `
      <details class="platform-menu">
        <summary>切換工具 <span aria-hidden="true">⌄</span></summary>
        <div class="platform-menu-list">
          <a href="../../tools/vocabulary-prompt/index.html">01 生詞簡報</a>
          <a href="../../tools/grammar-prompt/index.html">02 語法簡報</a>
          <a href="../../tools/visual-generator/index.html">03 視覺素材</a>
          <a href="../../tools/material-database/index.html">04 教材資料庫</a>
          <a href="../../tools/information-gap/index.html">05 資訊差</a>
          <a href="https://chinese-teaching-lab-cu4u3bx4cqwxk2gpbzzu9p.streamlit.app/" target="_blank" rel="noopener noreferrer">06 漢字拆解 ↗</a>
          <a href="https://chinese-teaching-lab-5it8sdked4k7yshyfmm3wc.streamlit.app/" target="_blank" rel="noopener noreferrer">07 聽力教材 ↗</a>
          <a href="https://chinese-teaching-lab-5ux8vxvc66gcp76bdp4g7v.streamlit.app/" target="_blank" rel="noopener noreferrer">08 句型診斷 ↗</a>
          <a href="../../tools/pinyin-lookup/index.html">09 拼音檢索</a>
          <a href="../../tools/material-database/speaking-companion.html">10 口說陪伴</a>
        </div>
      </details>`;
    header.append(nav);

    const menu = nav.querySelector(".platform-menu");
    document.addEventListener("click", (event) => {
      if (!nav.contains(event.target)) menu.removeAttribute("open");
    });
    menu.querySelector("summary").addEventListener("keydown", (event) => {
      if (event.key === "Escape") menu.removeAttribute("open");
    });
  }

  const footer = document.querySelector(".tool-footer");
  if (footer && !footer.dataset.platformVersion) {
    footer.dataset.platformVersion = "integrated";
    footer.textContent = "Chinese Teaching Lab · 華語教學智慧備課平台 · Tool 01–10 整合版";
  }
})();