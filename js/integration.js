/* Phase 7 shared data bridge: bundled NAER datasets + user-imported local records. */
(function(){
 "use strict";
 const KEY='ctl_material_dataset_v2';
 const LEGACY_KEY='ctl_material_dataset_v1';
 const $=id=>document.getElementById(id);
 const read=()=>{try{return JSON.parse(localStorage.getItem(KEY)||localStorage.getItem(LEGACY_KEY)||'null')}catch(e){return null}};
 const main=document.querySelector('[data-tool]'); if(!main) return;
 const id=main.dataset.tool;
 const box=document.createElement('section'); box.className='panel phase5-bridge';
 box.innerHTML=`<div class="bridge-head"><div><span class="tool-kicker">PHASE 7 · OFFICIAL DATA BRIDGE</span><h2>教材資料串接</h2><p class="muted">使用 Tool 04 內建的國教院正式詞表／語法點資料，以及你匯入的自訂教材資料。</p></div><span class="bridge-status" id="bridgeStatus">載入中…</span></div><div class="bridge-controls"><label class="field">資料類型<select id="bridgeKind"><option value="all">全部資料</option><option value="詞彙">詞彙</option><option value="語法">語法</option></select></label><label class="field">搜尋教材資料<input id="bridgeSearch" placeholder="輸入關鍵字，例如：正在、租屋"></label></div><div id="bridgeRows" class="bridge-rows"></div><div class="actions"><button type="button" class="btn" id="bridgeApply">帶入選取項目</button><a class="btn secondary" href="../material-database/index.html">前往 Tool 04 資料庫</a></div><p class="muted" id="bridgeHint">最多顯示前 100 筆；請用關鍵字縮小結果。</p>`;
 const intro=document.querySelector('.tool-intro'); if(intro) intro.after(box); else document.querySelector('main')?.prepend(box);
 const rows=$('bridgeRows'),status=$('bridgeStatus'); let data=[],baseData=[],baseLoaded=false;
 function escapeHtml(s){return String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
 async function loadBundled(){
  if(baseLoaded)return;
  const response=await fetch('../../data/official-dataset.json',{cache:'no-cache'});
  if(!response.ok)throw new Error(`HTTP ${response.status}`);
  const bundle=await response.json();
  const meta=new Map((bundle.datasets||[]).map(d=>[d.id,d]));
  baseData=(bundle.records||[]).map(r=>{const d=meta.get(r.datasetId)||{};return {...r,source:d.source||'國家教育研究院',version:d.version||'',publicationDate:d.publicationDate||'',sourceUrl:d.sourceUrl||bundle.sourceUrl||'',license:d.license||bundle.license||'',retrievedAt:d.retrievedAt||bundle.generatedAt||'',_bundled:true};});
  baseLoaded=true;
 }
 async function refresh(){
  status.textContent='載入資料中…';
  try{await loadBundled();}catch(e){/* saved records remain available when offline */}
  const payload=read();const extras=Array.isArray(payload?.records)?payload.records:[];
  const keys=new Set(baseData.map(r=>r.recordId));
  data=[...baseData,...extras.filter(r=>r.source!=='教學示範資料'&&(!r.recordId||!keys.has(r.recordId)))];
  status.textContent=data.length?`${data.length.toLocaleString()} 筆資料 · ${baseLoaded?'含國教院正式資料':'本機匯入資料'}`:'尚無可讀取資料';
  render();
 }
 function render(){
  const q=$('bridgeSearch').value.trim().toLowerCase(),kind=$('bridgeKind').value;
  const list=data.filter(r=>(kind==='all'||r.type===kind)&&(!q||[r.term,r.meaning,r.pos,r.example,r.pinyin,r.zhuyin,r.variant,r.relatedTerms,r.band,r.category].join(' ').toLowerCase().includes(q)));
  const shown=list.slice(0,100);
  rows.innerHTML=shown.length?shown.map(r=>`<label class="bridge-row"><input type="checkbox" value="${data.indexOf(r)}"><span><b>${escapeHtml(r.term)}</b><small>${escapeHtml(r.type||'未分類')} · ${escapeHtml(r.level||'未標示')} · ${escapeHtml(r.meaning||r.example||r.category||'無補充說明')}</small></span></label>`).join(''):'<p class="empty">目前沒有符合的教材資料。</p>';
  $('bridgeHint').textContent=`符合 ${list.length.toLocaleString()} 筆，顯示 ${shown.length.toLocaleString()} 筆；請用關鍵字縮小結果。`;
 }
 $('bridgeSearch').addEventListener('input',render);$('bridgeKind').addEventListener('change',render);
 window.addEventListener('storage',e=>{if(e.key===KEY||e.key===LEGACY_KEY)refresh()});
 $('bridgeApply').addEventListener('click',()=>{
  const selected=[...rows.querySelectorAll('input:checked')].map(x=>data[Number(x.value)]).filter(Boolean);
  if(!selected.length){$('bridgeHint').textContent='請先勾選要帶入的項目。';return;}
  const words=selected.filter(x=>x.type==='詞彙').map(x=>x.term),grammar=selected.filter(x=>x.type==='語法').map(x=>x.term);
  const form=$('generatorForm');if(!form){$('bridgeHint').textContent='此工具目前沒有可自動填入的提示詞欄位。';return;}
  const set=(name,value,mode='replace')=>{const field=form.elements.namedItem(name);if(!field||!value.length)return;const next=value.join('、');field.value=mode==='append'&&field.value.trim()?field.value.trim()+'、'+next:next;field.dispatchEvent(new Event('input',{bubbles:true}));};
  if(id==='01'){
   set('words',words);set('grammar',grammar,'append');
   const source=selected.map(x=>`${x.term}｜${x.meaning||x.example||''}｜${x.level||'未標示'}｜${x.source||'未標示'}／${x.version||'未標示'}`).join('\n');
   const extra=form.elements.namedItem('extra');if(extra)extra.value=(extra.value?extra.value+'\n':'')+'【Tool 04 資料參考】\n'+source;
  }
  if(id==='02'){
   set('grammar',grammar.length?grammar:words);set('known',words,'append');
   const details=selected.map(x=>`${x.term}（${x.level||'未標示'}）：${x.meaning||''} 例：${x.example||'未提供'}；來源：${x.source||'未標示'}／${x.version||'未標示'}`).join('\n');
   const source=form.elements.namedItem('source');if(source)source.value=(source.value?source.value+'\n':'')+'【Tool 04 資料參考，請教師核對】\n'+details;
  }
  $('bridgeHint').textContent=`已帶入 ${selected.length} 筆資料。原始分級與來源版本已附在參考內容中，請教師依課程目標核對。`;
 });
 refresh();
})();
