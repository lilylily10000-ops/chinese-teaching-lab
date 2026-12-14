import re
import streamlit as st

st.set_page_config(page_title="華語句型診斷與修正", page_icon="📝", layout="wide")
st.title("📝 華語句型診斷與修正")
st.caption("Chinese Teaching Lab｜句子檢視、常見錯誤提示與修正練習")
st.info("這是規則式教學輔助工具，不等同 AI 或教師評分。它只檢查部分常見格式與語序線索，無法完整判斷語境、語用或所有正確句型。")


def analyze(sentence: str, focus: list[str]) -> list[tuple[str, str]]:
    """Return only the heuristic hints requested by the selected focus areas."""
    findings = []
    selected = set(focus or [])
    if "語序" in selected and re.search(r"去.*了.*(學校|公司|圖書館|餐廳)", sentence):
        findings.append(("可能的語序問題", "若「了」表示動作完成，常見語序是「去＋地點＋了」，例如「我昨天去了圖書館」。仍須依原意判斷。"))
    if "了／過／著" in selected and re.search(r"了.*了|過.*過|著.*著", sentence):
        findings.append(("動態助詞使用提醒", "請檢查「了／過／著」的語意與搭配。此規則只標示可能需要教師檢視的重複形式。"))
    if "量詞" in selected and re.search(r"一個.*水|一個.*錢", sentence):
        findings.append(("量詞搭配提醒", "請確認名詞前的量詞是否自然，例如「一杯水」、「一筆錢」。"))
    if "介詞與位置詞" in selected and re.search(r"在.*昨天|昨天.*在.*了", sentence):
        findings.append(("時間與處所位置提醒", "請檢查時間詞、處所詞與動詞的順序；不同句型可能有不同安排。"))
    if "詞語搭配" in selected and re.search(r"很喜歡.*極了|非常.*很", sentence):
        findings.append(("程度副詞／搭配提醒", "「非常」與「很」通常不需要連續使用，可依語氣保留其中一個。"))
    if "語序" in selected and "如果" in sentence and "就" not in sentence:
        findings.append(("條件句提示", "若是完整的假設條件句，可檢查是否需要「如果……就……」結構。"))
    if not findings:
        findings.append(("未發現所選規則可辨識的明顯問題", "這不代表句子一定完全正確。請再確認語意、語境、語氣及詞語搭配。"))
    return findings


with st.form("diagnosis"):
    sentence = st.text_area("輸入學生句子", placeholder="例如：我昨天去學校了圖書館。", height=120)
    level = st.selectbox("學生程度", ["初級", "中級", "高級"])
    focus = st.multiselect("希望檢查的面向", ["語序", "了／過／著", "量詞", "介詞與位置詞", "詞語搭配"], default=["語序", "了／過／著"])
    submitted = st.form_submit_button("開始診斷", type="primary")

if submitted:
    if not sentence.strip():
        st.error("請先輸入一個句子。")
    else:
        findings = analyze(sentence.strip(), focus)
        st.subheader("診斷結果")
        for title, description in findings:
            st.markdown(f"**{title}**")
            st.write(description)
        st.subheader("教師回饋紀錄")
        corrected = st.text_area("教師確認後的建議句", sentence, key="corrected")
        reason = st.text_area("修正原因／教學說明", placeholder="請說明語序、語法或搭配的原因。", key="reason")
        report = (
            f"原句：{sentence}\n程度：{level}\n檢查面向：{'、'.join(focus)}\n\n診斷：\n"
            + "\n".join([f"- {title}：{description}" for title, description in findings])
            + f"\n\n教師確認後的建議句：{corrected}\n修正說明：{reason}"
        )
        st.subheader("完整診斷紀錄（可複製）")
        st.code(report, language=None)
        st.download_button("下載診斷紀錄 TXT", report, file_name="華語句型診斷紀錄.txt", mime="text/plain")
