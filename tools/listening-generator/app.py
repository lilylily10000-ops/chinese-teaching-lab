import re
import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from tools.shared.material_import import parse_material_file

st.set_page_config(page_title="華語聽力教材產生器", page_icon="🎧", layout="wide")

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

st.title("🎧 華語聽力教材產生器")
st.caption("Chinese Teaching Lab｜從課文或主題建立聽力練習")
st.info("此版本會依據教師提供的內容建立聽力稿與題目草稿；不會自動合成語音。教師請先核對答案與程度適切性。")

st.subheader("Tool 04 教材資料串接")
st.caption("先在 Tool 04 匯出 JSON／CSV 資料包，再上傳至此處。可輸入本課要參照的詞彙或語法點名稱。")
uploaded_material = st.file_uploader("上傳 Tool 04 教材資料包（JSON 或 CSV）", type=["json", "csv"], key="tool07_material_file")
material_records = []
if uploaded_material is not None:
    try:
        material_records, material_datasets = parse_material_file(uploaded_material)
        st.success(f"已匯入 {len(material_records):,} 筆教材資料。")
        if material_datasets:
            st.caption("資料集：" + "、".join(str(item.get("version") or item.get("id") or "未標示") for item in material_datasets[:4]))
    except ValueError as exc:
        st.error(f"教材資料匯入失敗：{exc}")

material_term_text = st.text_input("本課目標詞彙／語法（可多個，以頓號分隔）", key="tool07_material_terms")
requested_material_terms = {term.strip() for term in material_term_text.replace("，", "、").split("、") if term.strip()}
selected_materials = [record for record in material_records if record.get("term") in requested_material_terms]
if requested_material_terms and material_records:
    matched_terms = {record.get("term") for record in selected_materials}
    missing_terms = sorted(requested_material_terms - matched_terms)
    st.caption(f"Tool 04 對照到 {len(matched_terms)} 個項目。" + (f" 未找到：{'、'.join(missing_terms)}。" if missing_terms else ""))
    for record in selected_materials[:10]:
        st.write(f"• {record['term']}｜{record.get('type', '')}｜{record.get('level', '未標示')}：{record.get('meaning') or '尚無釋義'}")



def sentences_from(text: str) -> list[str]:
    """Split source text into sentence-like units while retaining punctuation."""
    return [part.strip() for part in re.split(r"(?<=[。！？!?])", text or "") if part.strip()]


def generate_questions(text: str, mode: str, count: int) -> list[str]:
    """Create editable question drafts from the teacher-provided script."""
    sentences = sentences_from(text)
    if not sentences:
        return []
    questions = []
    for index in range(max(0, count)):
        sentence = sentences[index % len(sentences)]
        question_mode = mode
        if question_mode == "混合題型":
            question_mode = ["選擇題", "是非題", "簡答題"][index % 3]
        if question_mode == "是非題":
            question = f"{index + 1}. 請判斷：{sentence}（是／否）"
        elif question_mode == "簡答題":
            question = f"{index + 1}. 根據聽力內容，請說明：{sentence}"
        else:
            question = (
                f"{index + 1}. 根據聽力內容，下列哪一項最符合？\n"
                f"A. {sentence}\nB. 聽力中沒有提到這件事\nC. 與聽力內容相反"
            )
        questions.append(question)
    return questions


with st.form("listening_form"):
    topic = st.text_input("聽力主題", "週末計畫")
    level = st.selectbox("學生程度", ["初級（A1–A2）", "中級（B1–B2）", "高級（C1–C2）"])
    source = st.text_area("課文／情境資料", placeholder="貼上課文，或簡述希望出現的人物、地點與事件……", height=180)
    mode = st.selectbox("題型", ["選擇題", "是非題", "簡答題", "混合題型"])
    num = st.slider("題目數量", 3, 10, 5)
    focus = st.text_input("聽力理解重點（選填）", "人物、時間、地點、原因與結果")
    submitted = st.form_submit_button("產生聽力教材", type="primary")

if submitted:
    if not source.strip():
        st.error("請先貼上課文或輸入情境資料。")
    else:
        sentences = sentences_from(source)
        if not sentences:
            sentences = [source.strip()]
        st.session_state.pop("edited_script", None)
        st.session_state.pop("edited_questions", None)
        st.session_state["listen_data"] = {
            "topic": topic.strip() or "未命名主題",
            "level": level,
            "source": source.strip(),
            "mode": mode,
            "num": num,
            "focus": focus.strip() or "教師自訂",
            "materials": selected_materials,
        }
        st.success("已建立聽力教材草稿！")

if "listen_data" in st.session_state:
    data = st.session_state["listen_data"]
    st.subheader("一、聽力逐字稿")
    st.text_area("可編輯逐字稿", data["source"], height=180, key="edited_script")
    st.subheader("二、理解題目草稿")
    active_script = st.session_state.get("edited_script", data["source"])
    if not active_script.strip():
        st.error("逐字稿不可留白；請先輸入或恢復聽力內容。")
    questions = generate_questions(active_script, data["mode"], data["num"])
    generated_questions = "\n\n".join(questions) if questions else "（尚未產生題目）"
    st.text_area("題目（可編輯）", generated_questions, height=260, key="edited_questions")
    st.subheader("三、Tool 04 教材參照")
    if data.get("materials"):
        for record in data["materials"][:10]:
            st.write(f"- {record['term']}｜{record.get('type', '')}｜{record.get('level', '未標示')}：{record.get('meaning') or '尚無釋義'}")
            if record.get("example"):
                st.caption("例句：" + record["example"])
    else:
        st.caption("本次未選用 Tool 04 詞彙／語法參照資料。")
    st.subheader("四、教師使用建議")
    st.write(f"- 程度：{data['level']}；主題：{data['topic']}")
    st.write(f"- 理解重點：{data['focus']}")
    st.write("- 第一遍：掌握主旨；第二遍：記錄細節；第三遍：核對答案與語言線索。")
    st.warning("注意：目前題目是依逐字稿句子產生的練習草稿，選擇題答案可能過於明顯，教師應調整干擾選項並建立正式答案。")

    export = (
        f"主題：{data['topic']}\n程度：{data['level']}\n\n【聽力逐字稿】\n"
        f"{st.session_state.get('edited_script', data['source'])}\n\n【理解題】\n"
        f"{st.session_state.get('edited_questions', generated_questions)}"
    )
    if data.get("materials"):
        export += "\\n\\n【Tool 04 教材參照】\\n" + "\\n".join(
            f"- {item['term']}｜{item.get('type', '')}｜{item.get('level', '未標示')}｜{item.get('meaning') or '尚無釋義'}｜例句：{item.get('example') or '未提供'}"
            for item in data["materials"][:10]
        )
    st.subheader("完整教材（可複製）")
    st.code(export, language=None)
    st.download_button("下載聽力教材 TXT", export, file_name="華語聽力教材.txt", mime="text/plain")
