import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from tools.shared.material_import import parse_material_file

st.set_page_config(page_title="漢字拆解與形近字辨識", page_icon="🈶", layout="wide")

st.markdown(r"""
<style>
.ctl-platform-nav{margin:0 0 1.35rem;padding:1rem 1.15rem;border:1px solid #dce8dc;border-radius:18px;background:linear-gradient(120deg,#edf4ee 0%,#fffefa 100%);box-shadow:0 6px 22px rgba(35,65,45,.05)}
.ctl-platform-top{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:.8rem}
.ctl-platform-kicker{font-size:.68rem;font-weight:850;letter-spacing:.13em;color:#688871}
.ctl-platform-name{font-size:1.08rem;font-weight:850;color:#254735;line-height:1.4}
.ctl-platform-home{white-space:nowrap;padding:.5rem .85rem;border-radius:999px;background:#315b45;color:#fff!important;text-decoration:none!important;font-size:.78rem;font-weight:750}
.ctl-platform-links{display:flex;flex-wrap:wrap;gap:.45rem}
.ctl-platform-links a{display:inline-flex;align-items:center;border:1px solid #d9e5d8;border-radius:999px;padding:.42rem .7rem;background:#fffefa;color:#315b45!important;text-decoration:none!important;font-size:.76rem;font-weight:750}
.ctl-platform-links a:hover,.ctl-platform-links a:focus-visible{background:#315b45;color:#fff!important;border-color:#315b45}
.ctl-platform-note{margin:.7rem 0 0;color:#6c7d70;font-size:.72rem;line-height:1.6}
@media(max-width:640px){.ctl-platform-top{align-items:flex-start;flex-direction:column}.ctl-platform-links a{font-size:.72rem}}
</style>
<div class="ctl-platform-nav">
  <div class="ctl-platform-top">
    <div><div class="ctl-platform-kicker">CHINESE TEACHING LAB · TOOLKIT</div><div class="ctl-platform-name">華語教學智慧備課平台</div></div>
    <a class="ctl-platform-home" href="https://lilylily10000-ops.github.io/chinese-teaching-lab/" target="_blank" rel="noopener noreferrer">平台首頁 ↗</a>
  </div>
  <div class="ctl-platform-links">
    <a href="https://lilylily10000-ops.github.io/chinese-teaching-lab/tools/vocabulary-prompt/index.html" target="_blank" rel="noopener noreferrer">01 生詞簡報</a>
    <a href="https://lilylily10000-ops.github.io/chinese-teaching-lab/tools/grammar-prompt/index.html" target="_blank" rel="noopener noreferrer">02 語法簡報</a>
    <a href="https://lilylily10000-ops.github.io/chinese-teaching-lab/tools/visual-generator/index.html" target="_blank" rel="noopener noreferrer">03 視覺素材</a>
    <a href="https://lilylily10000-ops.github.io/chinese-teaching-lab/tools/material-database/index.html" target="_blank" rel="noopener noreferrer">04 教材資料庫</a>
    <a href="https://lilylily10000-ops.github.io/chinese-teaching-lab/tools/information-gap/index.html" target="_blank" rel="noopener noreferrer">05 資訊差</a>
    <a href="https://chinese-teaching-lab-cu4u3bx4cqwxk2gpbzzu9p.streamlit.app/" target="_blank" rel="noopener noreferrer">06 漢字拆解</a>
    <a href="https://chinese-teaching-lab-5it8sdked4k7yshyfmm3wc.streamlit.app/" target="_blank" rel="noopener noreferrer">07 聽力教材</a>
    <a href="https://chinese-teaching-lab-5ux8vxvc66gcp76bdp4g7v.streamlit.app/" target="_blank" rel="noopener noreferrer">08 句型診斷</a>
    <a href="https://lilylily10000-ops.github.io/chinese-teaching-lab/tools/pinyin-lookup/index.html" target="_blank" rel="noopener noreferrer">09 拼音檢索</a>
    <a href="https://lilylily10000-ops.github.io/chinese-teaching-lab/tools/material-database/speaking-companion.html" target="_blank" rel="noopener noreferrer">10 口說陪伴</a>
  </div>
  <p class="ctl-platform-note">工具 06–08 為獨立 Streamlit 雲端應用；工具 10 目前可使用規則式示範模式。</p>
</div>""", unsafe_allow_html=True)

st.title("🈶 漢字拆解與形近字辨識")
st.caption("Chinese Teaching Lab｜漢字結構觀察、形近字比較與練習單")
st.info("本工具提供教學用的部件提示與辨識練習。漢字拆解可能有不同分析方式，請以字典、字源資料及教材說明核對；系統不會把簡化的部件提示當成完整字源考證。")

st.subheader("Tool 04 教材資料串接")
st.caption("Streamlit 與 GitHub Pages 位於不同網域，需先在 Tool 04 匯出 JSON／CSV，再於此處上傳。")
uploaded_material = st.file_uploader("上傳 Tool 04 教材資料包（JSON 或 CSV）", type=["json", "csv"], key="tool06_material_file")
material_records = []
if uploaded_material is not None:
    try:
        material_records, material_datasets = parse_material_file(uploaded_material)
        st.success(f"已匯入 {len(material_records):,} 筆教材資料，可用於查找包含目標字的詞彙。")
        if material_datasets:
            st.caption("資料集：" + "、".join(str(item.get("version") or item.get("id") or "未標示") for item in material_datasets[:4]))
    except ValueError as exc:
        st.error(f"教材資料匯入失敗：{exc}")


known = {
    "明": ("左右結構", "日＋月", "日、月都與明亮意象有關（教學聯想）"),
    "休": ("左右結構", "亻＋木", "可用「人靠著樹休息」作為記憶聯想"),
    "好": ("左右結構", "女＋子", "可觀察左右部件與整字結構"),
    "林": ("品字／左右組合", "木＋木", "兩個木組成林"),
    "森": ("品字結構", "木＋木＋木", "三個木組成森"),
    "問": ("半包圍／門字框", "門＋口", "注意外框與內部部件"),
    "聞": ("半包圍／門字框", "門＋耳", "與「問」比較內部部件"),
    "清": ("左右結構", "氵＋青", "三點水常見於水或液體相關字義"),
    "晴": ("左右結構", "日＋青", "日字旁常見於天氣、日光相關字"),
    "請": ("左右結構", "言字旁＋青", "言字旁常與說話、語言行為有關"),
    "情": ("左右結構", "忄＋青", "豎心旁常與心理、情感相關"),
    "媽": ("左右結構", "女＋馬", "女字旁常見於部分與女性相關的字"),
    "嗎": ("左右結構", "口＋馬", "口字旁可提示語氣詞或口語功能"),
}
pairs = {"晴": ["清", "請", "情"], "清": ["晴", "請", "情"], "請": ["晴", "清", "情"], "情": ["晴", "清", "請"], "問": ["聞"], "聞": ["問"], "媽": ["嗎"], "嗎": ["媽"]}

tab1, tab2 = st.tabs(["單字拆解", "形近字練習"])
with tab1:
    char = st.text_input("輸入一個漢字", "清", max_chars=1).strip()
    manual = st.text_input("教師可補充／修正部件（選填）", placeholder="例如：氵＋青").strip()

    material_matches = [
        record for record in material_records
        if char and record.get("type") == "詞彙" and char in record.get("term", "")
    ]
    if material_matches:
        st.subheader("Tool 04 對照詞彙")
        for record in material_matches[:12]:
            st.markdown(
                f"**{record['term']}**｜{record.get('level', '未標示')}｜"
                f"{record.get('meaning') or '尚無釋義'}"
            )
            if record.get("example"):
                st.caption("例句：" + record["example"])
    elif material_records and char:
        st.info("匯入的 Tool 04 資料中，沒有找到包含此字的詞彙。")

    if char:
        if char in known:
            structure, parts, hint = known[char]
            st.subheader(f"「{char}」字形觀察")
            c1, c2, c3 = st.columns(3)
            c1.metric("結構", structure)
            c2.metric("部件提示", manual or parts)
            c3.metric("字數", len(char))
            st.write("**教學記憶提示：**", hint)
        else:
            st.warning("目前內建字表沒有這個字的可靠拆解資料。請使用下方教師補充欄，或查核字典後再帶入課堂。")
            st.write("**輸入字：**", char)
            st.write("**教師補充部件：**", manual or "尚未填寫")
    else:
        st.warning("請輸入一個漢字。")

    record_lines = [f"漢字：{char or '未輸入'}", f"教師補充部件：{manual or '未填寫'}"]
    if char in known:
        structure, parts, hint = known[char]
        record_lines.extend([f"結構：{structure}", f"部件提示：{manual or parts}", f"教學提示：{hint}"])
    if material_matches:
        record_lines.append("Tool 04 對照詞彙：" + "、".join(record.get("term", "") for record in material_matches[:12]))
    record_text = "\n".join(record_lines) + "\n"
    st.subheader("單字觀察紀錄（可複製）")
    st.code(record_text, language=None)
    st.download_button("下載單字觀察紀錄", record_text, file_name="漢字觀察紀錄.txt", mime="text/plain")

with tab2:
    base = st.selectbox("選擇辨識目標字", list(pairs.keys()))
    choices = pairs.get(base, [])
    if choices:
        st.write(f"請觀察「{base}」與下列字的差異：")
        for other in choices:
            st.markdown(f"- **{base}／{other}**：比較部件位置、偏旁與整體字形。")
    else:
        st.info("這個字目前沒有內建形近字組合，可自行輸入練習字。")
    custom = st.text_input("自訂形近字（用頓號分隔）", "晴、清、請、情")
    custom_chars = [item.strip() for item in custom.replace("，", "、").split("、") if item.strip()]
    st.write("**自訂比較字：**", "、".join(custom_chars) if custom_chars else "尚未輸入")
    st.write("**辨識練習題**")
    st.write("請選出符合句意的字：今天天氣很（　）。")
    answer = st.radio("選擇答案", ["晴", "清", "請", "情"], horizontal=True, key="char_answer")
    if st.button("檢查答案"):
        if answer == "晴":
            st.success("答對了！「晴」與天氣、日光有關。")
        else:
            st.error("再觀察語境：「天氣很……」需要表示天氣狀態的字。")

st.divider()
st.caption("教學建議：先讓學生觀察共同部件，再聚焦差異部件，最後放進詞語或句子中辨義。")
