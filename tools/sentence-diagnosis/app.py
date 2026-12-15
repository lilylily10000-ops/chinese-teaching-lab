import re
import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from tools.shared.material_import import parse_material_file


st.set_page_config(
    page_title="華語句型診斷與修正",
    page_icon="📝",
    layout="wide",
)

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


st.title("📝 華語句型診斷與修正")
st.caption("Chinese Teaching Lab｜句子檢視、常見錯誤提示與修正練習")

st.info(
    "本工具目前採用規則式提示，不等同 AI 判分或教師評量。"
    "它只能標記部分常見語序、助詞、量詞與搭配線索；"
    "實際正確性仍需結合語境、語意與教師判斷。"
)


FOCUS_OPTIONS = ["語序", "了／過／著", "量詞", "介詞與位置詞", "詞語搭配"]

SAMPLE_SENTENCES = {
    "選擇範例（不載入）": "",
    "語序範例：我昨天去學校了圖書館。": "我昨天去學校了圖書館。",
    "量詞範例：我想喝一個水。": "我想喝一個水。",
    "條件句範例：如果明天下雨，我在家。": "如果明天下雨，我在家。",
    "程度副詞範例：這本書非常很好看。": "這本書非常很好看。",
}


def analyze(sentence: str, focus: list[str]) -> list[tuple[str, str, str]]:
    """Return cautious, rule-based teaching hints; never claim full grammatical assessment."""
    findings: list[tuple[str, str, str]] = []
    selected = set(focus or [])

    if "語序" in selected:
        # Preserve both location components when a learner places 了
        # between a location modifier and its head noun.
        location_pattern = re.search(
            r"(?P<prefix>.*?)去(?P<modifier>[^，。！？；]{1,8})了"
            r"(?P<place>學校|公司|圖書館|餐廳|醫院)",
            sentence,
        )
        if location_pattern:
            prefix = location_pattern.group("prefix")
            modifier = location_pattern.group("modifier")
            place = location_pattern.group("place")
            suffix = sentence[location_pattern.end():]
            joined_form = f"{prefix}去了{modifier}{place}{suffix}"
            possessive_form = f"{prefix}去{modifier}的{place}{suffix}"
            findings.append((
                "語序線索",
                "句子中「去、了、地點」的排列可能需要檢查。",
                f"請先確認原意。若「{modifier}」與「{place}」合起來表示目的地，"
                f"可改為「{joined_form}」；若表示所屬關係，也可說「{possessive_form}」。"
                "以上是依原句保留地點資訊的參考說法，仍請依實際語境選擇。",
            ))
        elif re.search(r"去.{0,8}了.{0,8}(學校|公司|圖書館|餐廳|醫院)", sentence):
            findings.append((
                "語序線索",
                "句子中「去、了、地點」的排列可能需要檢查。",
                "若「了」表示動作完成，常見語序是「去＋了＋地點」，例如「我昨天去了圖書館」。"
                "請確認原句想表達的時間與目的地。",
            ))

    if "了／過／著" in selected:
        if re.search(r"了.{0,6}了|過.{0,6}過|著.{0,6}著", sentence):
            findings.append((
                "動態助詞線索",
                "句中可能出現重複的動態助詞。",
                "請確認每個「了／過／著」的語意與句法位置；有些重複形式在特定語境中可能成立，不能只靠字面判定。",
            ))

    if "量詞" in selected and re.search(r"一個.{0,3}(水|錢|茶|米|牛奶)", sentence):
        findings.append((
            "量詞搭配線索",
            "名詞前的量詞可能不夠自然。",
            "可依實際語意考慮「一杯水」、「一筆錢」、「一杯茶」等說法。",
        ))

    if "介詞與位置詞" in selected:
        if re.search(r"在.{0,6}昨天|昨天.{0,6}在.{0,6}了", sentence):
            findings.append((
                "時間與處所位置線索",
                "時間詞、處所詞與動詞的位置可能需要檢查。",
                "可先確認時間背景，再安排處所與動作；不同句型仍可能有不同語序。",
            ))

    if "詞語搭配" in selected:
        if re.search(r"非常.{0,3}很|很.{0,3}極了", sentence):
            findings.append((
                "程度副詞搭配線索",
                "句中可能連續使用了不必要的程度表達。",
                "可依語氣保留其中一種表達，例如「非常好看」或「好看極了」。",
            ))

    if "語序" in selected and "如果" in sentence and "就" not in sentence:
        findings.append((
            "條件句線索",
            "句子有「如果」，但沒有找到「就」。",
            "若要表達完整的假設結果，可檢查是否需要「如果……就……」；但省略「就」不一定代表錯誤。",
        ))

    if not findings:
        findings.append((
            "未發現所選規則可辨識的明顯線索",
            "目前的規則沒有標記出明顯問題。",
            "這不代表句子一定完全正確。仍請檢查語意、語境、語氣、詞語搭配與標點。",
        ))

    return findings


def make_report(
    sentence: str,
    level: str,
    focus: list[str],
    findings: list[tuple[str, str, str]],
    corrected: str,
    reason: str,
) -> str:
    lines = [
        "華語句型診斷與修正紀錄",
        "=" * 30,
        f"原句：{sentence}",
        f"學生程度：{level}",
        f"檢查面向：{'、'.join(focus) if focus else '未選擇'}",
        "",
        "規則式提示：",
    ]
    for index, (title, summary, suggestion) in enumerate(findings, start=1):
        lines.extend([
            f"{index}. {title}",
            f"   觀察：{summary}",
            f"   教學建議：{suggestion}",
        ])
    lines.extend([
        "",
        f"教師確認後的建議句：{corrected or '尚未填寫'}",
        f"修正原因／教學說明：{reason or '尚未填寫'}",
        "",
        "提醒：此工具僅提供規則式教學提示，不是自動評分或完整語法判定。",
    ])
    return "\n".join(lines)


def clear_result() -> None:
    st.session_state.pop("diagnosis_result", None)
    st.session_state.pop("teacher_corrected", None)
    st.session_state.pop("teacher_reason", None)
    st.session_state["sentence_input"] = ""
    st.session_state["level_input"] = "初級"
    st.session_state["focus_input"] = ["語序", "了／過／著"]


st.subheader("Tool 04 教材資料串接")
st.caption("Tool 04 與此 Streamlit 工具位於不同網域，需先在 Tool 04 匯出 JSON／CSV，再於此處上傳。")
uploaded_material = st.file_uploader("上傳 Tool 04 教材資料包（JSON 或 CSV）", type=["json", "csv"], key="tool08_material_file")
material_records = []
if uploaded_material is not None:
    try:
        material_records, material_datasets = parse_material_file(uploaded_material)
        st.success(f"已匯入 {len(material_records):,} 筆教材資料，可供診斷時參照。")
        if material_datasets:
            st.caption("資料集：" + "、".join(str(item.get("version") or item.get("id") or "未標示") for item in material_datasets[:4]))
    except ValueError as exc:
        st.error(f"教材資料匯入失敗：{exc}")

material_term_text = st.text_input("本次要參照的 Tool 04 詞彙／語法點（可多個，以頓號分隔）", key="tool08_material_terms")
requested_material_terms = {term.strip() for term in material_term_text.replace("，", "、").split("、") if term.strip()}
selected_materials = [record for record in material_records if record.get("term") in requested_material_terms]
if requested_material_terms and material_records:
    matched_terms = {record.get("term") for record in selected_materials}
    missing_terms = sorted(requested_material_terms - matched_terms)
    st.caption(f"Tool 04 對照到 {len(matched_terms)} 個項目。" + (f" 未找到：{'、'.join(missing_terms)}。" if missing_terms else ""))
    for record in selected_materials[:10]:
        st.write(f"• {record['term']}｜{record.get('type', '')}｜{record.get('level', '未標示')}：{record.get('meaning') or '尚無釋義'}")


with st.expander("使用方式與判讀提醒", expanded=False):
    st.markdown(
        "1. 輸入學生的原句。\n"
        "2. 選擇學生程度與希望檢查的面向。\n"
        "3. 閱讀系統提供的語言線索，再由教師確認。\n"
        "4. 填寫建議句與修正原因，最後下載診斷紀錄。"
    )
    st.caption("系統只檢查已設定的規則，不會理解所有語境，也不會自動替學生判定成績。")


sample = st.selectbox("參考範例", list(SAMPLE_SENTENCES.keys()), key="sample_sentence")
if st.button("將範例帶入句子欄位") and sample != "選擇範例（不載入）":
    st.session_state["sentence_input"] = SAMPLE_SENTENCES[sample]
    st.rerun()

with st.form("diagnosis_form"):
    sentence = st.text_area(
        "輸入學生句子",
        key="sentence_input",
        placeholder="例如：我昨天去學校了圖書館。",
        height=130,
    )
    col_level, col_focus = st.columns([1, 2])
    with col_level:
        level = st.selectbox(
            "學生程度",
            ["初級", "中級", "高級"],
            key="level_input",
        )
    with col_focus:
        focus = st.multiselect(
            "希望檢查的面向",
            FOCUS_OPTIONS,
            default=["語序", "了／過／著"],
            key="focus_input",
        )
    submitted = st.form_submit_button("開始診斷", type="primary", use_container_width=True)

if submitted:
    clean_sentence = sentence.strip()
    if not clean_sentence:
        st.error("請先輸入一個句子，再開始診斷。")
    else:
        st.session_state["diagnosis_result"] = {
            "sentence": clean_sentence,
            "level": level,
            "focus": focus,
            "findings": analyze(clean_sentence, focus),
            "materials": selected_materials,
        }
        st.session_state.pop("teacher_corrected", None)
        st.session_state.pop("teacher_reason", None)

result = st.session_state.get("diagnosis_result")
if result:
    st.divider()
    st.subheader("診斷結果")
    metric_a, metric_b, metric_c = st.columns(3)
    metric_a.metric("原句字數", len(result["sentence"]))
    metric_b.metric("檢查面向", len(result["focus"]))
    metric_c.metric("提示項目", len(result["findings"]))

    st.markdown("**學生原句**")
    st.info(result["sentence"])
    st.caption(f"程度：{result['level']}｜檢查面向：{'、'.join(result['focus']) if result['focus'] else '未選擇'}")

    for index, (title, summary, suggestion) in enumerate(result["findings"], start=1):
        with st.container(border=True):
            st.markdown(f"**{index}. {title}**")
            st.write(summary)
            st.caption("教學建議")
            st.write(suggestion)

    st.subheader("教師回饋與修正")
    corrected = st.text_area(
        "教師確認後的建議句",
        value=result["sentence"],
        key="teacher_corrected",
        height=90,
    )
    reason = st.text_area(
        "修正原因／教學說明",
        key="teacher_reason",
        placeholder="請說明語序、語法或詞語搭配的原因。",
        height=100,
    )

    report = make_report(
        result["sentence"],
        result["level"],
        result["focus"],
        result["findings"],
        corrected.strip(),
        reason.strip(),
    )
    if result.get("materials"):
        st.subheader("Tool 04 教材對照")
        for record in result["materials"][:10]:
            st.write(f"- {record['term']}｜{record.get('type', '')}｜{record.get('level', '未標示')}：{record.get('meaning') or '尚無釋義'}")
            if record.get("example"):
                st.caption("例句：" + record["example"])
        report += "\\n\\nTool 04 教材參照：\\n" + "\\n".join(
            f"- {item['term']}｜{item.get('type', '')}｜{item.get('level', '未標示')}｜{item.get('meaning') or '尚無釋義'}｜例句：{item.get('example') or '未提供'}"
            for item in result["materials"][:10]
        )
    st.subheader("完整診斷紀錄")
    st.code(report, language=None)
    st.download_button(
        "下載診斷紀錄 TXT",
        data=report.encode("utf-8"),
        file_name="華語句型診斷紀錄.txt",
        mime="text/plain",
        use_container_width=True,
    )
    st.button("清除本次診斷", on_click=clear_result)

st.divider()
st.caption(
    "Chinese Teaching Lab｜工具提供的是教學輔助線索；"
    "最後的語言判斷與修正應由教師結合課程目標及上下文確認。"
)
