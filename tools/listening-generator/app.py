import re
import streamlit as st

st.set_page_config(page_title="華語聽力教材產生器", page_icon="🎧", layout="wide")
st.title("🎧 華語聽力教材產生器")
st.caption("Chinese Teaching Lab｜從課文或主題建立聽力練習")
st.info("此版本會依據教師提供的內容建立聽力稿與題目草稿；不會自動合成語音。教師請先核對答案與程度適切性。")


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
    st.subheader("三、教師使用建議")
    st.write(f"- 程度：{data['level']}；主題：{data['topic']}")
    st.write(f"- 理解重點：{data['focus']}")
    st.write("- 第一遍：掌握主旨；第二遍：記錄細節；第三遍：核對答案與語言線索。")
    st.warning("注意：目前題目是依逐字稿句子產生的練習草稿，選擇題答案可能過於明顯，教師應調整干擾選項並建立正式答案。")

    export = (
        f"主題：{data['topic']}\n程度：{data['level']}\n\n【聽力逐字稿】\n"
        f"{st.session_state.get('edited_script', data['source'])}\n\n【理解題】\n"
        f"{st.session_state.get('edited_questions', generated_questions)}"
    )
    st.subheader("完整教材（可複製）")
    st.code(export, language=None)
    st.download_button("下載聽力教材 TXT", export, file_name="華語聽力教材.txt", mime="text/plain")
