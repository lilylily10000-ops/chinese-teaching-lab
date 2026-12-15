/* Shared Phase 5 navigation and workspace identity */
(function(){
 const header=document.querySelector('.tool-header'); if(!header)return;
 if(!header.querySelector('.platform-nav')){
  const nav=document.createElement('nav');nav.className='platform-nav';nav.setAttribute('aria-label','平台工具導覽');
  nav.innerHTML='<a href="../../index.html">平台首頁</a><a href="../vocabulary-prompt/index.html">01 生詞</a><a href="../grammar-prompt/index.html">02 語法</a><a href="../visual-generator/index.html">03 視覺</a><a href="../material-database/index.html">04 教材庫</a><a href="../information-gap/index.html">05 資訊差</a><a href="../material-database/speaking-companion.html">10 口說</a>';
  header.append(nav);
 }
 const footer=document.querySelector('.tool-footer');if(footer&&!footer.dataset.phase6){footer.dataset.phase6='true';footer.textContent='Chinese Teaching Lab · 華語教學智慧備課平台 · Phase 6 功能測試版';}
})();
