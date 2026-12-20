import streamlit as st
import os
import requests
from google import genai
from google.genai import types
from gtts import gTTS
from io import BytesIO

# =====================================
# PAGE CONFIG
# =====================================

st.set_page_config(
    page_title="Student Assistant AI",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================
# API CONFIGURATION
# =====================================

API_KEY = st.secrets.get("GEMINI_API_KEY", os.getenv("GEMINI_API_KEY", ""))

MODEL = "gemini-3.8-flash"

if not API_KEY:
    st.error("Gemini API key is missing. Add GEMINI_API_KEY in Streamlit Secrets.")
    st.stop()

try:
    client = genai.Client(api_key=API_KEY)
except Exception as e:
    st.error(f"API connection error: {e}")
    st.stop()

# =====================================
# DESIGN
# =====================================

st.markdown("""
<style>
.stApp {
    background-color: #f5f7fc;
}
.block-container {
    padding-top: 2rem;
}
.main-title {
    text-align: center;
    color: #234b91;
    font-size: 38px;
    font-weight: 800;
}
.sub-title {
    text-align: center;
    color: #64748b;
    font-size: 16px;
}
div[data-testid="stSidebar"] {
    background-color: #edf2ff;
}
.stButton button {
    border-radius: 10px;
    font-weight: 600;
}
</style>
""", unsafe_allow_html=True)

# =====================================
# SESSION STATE
# =====================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "notes" not in st.session_state:
    st.session_state.notes = ""

if "quiz" not in st.session_state:
    st.session_state.quiz = ""

if "study_tasks" not in st.session_state:
    st.session_state.study_tasks = []

if "completed_tasks" not in st.session_state:
    st.session_state.completed_tasks = []

# =====================================
# HELPER FUNCTIONS
# =====================================

def ask_ai(prompt, attachments=None):
    contents = [prompt]

    if attachments:
        contents.extend(attachments)

    response = client.models.generate_content(
        model=MODEL,
        contents=contents
    )

    return response.text or "No answer generated. Please try again."


def make_voice(text, language):
    codes = {
        "English": "en",
        "Kannada": "kn",
        "Hindi": "hi"
    }

    audio = BytesIO()

    tts = gTTS(
        text=text,
        lang=codes[language]
    )

    tts.write_to_fp(audio)
    audio.seek(0)

    return audio


# =====================================
# SIDEBAR
# =====================================

with st.sidebar:

    st.title("🎓 Student Assistant AI")
    st.caption("Your Smart Study Partner")

    st.divider()

    st.subheader("📚 Select Subject")

    subjects = [
        "General",
        "Python",
        "Java",
        "C Programming",
        "C++",
        "Data Structures",
        "Algorithms",
        "DBMS",
        "Computer Networks",
        "Operating Systems",
        "Software Engineering",
        "Mathematics",
        "Artificial Intelligence",
        "Machine Learning",
        "IoT",
        "Theory of Computation",
        "Web Development",
        "Cloud Computing",
        "Cyber Security",
        "Blockchain"
    ]

    subject = st.selectbox(
        "Choose or type any subject",
        subjects,
        accept_new_options=True
    )

    st.divider()

    st.subheader("📝 Answer Format")

    answer_format = st.selectbox(
        "Select answer style",
        [
            "Simple Explanation",
            "VTU 2 Marks",
            "VTU 5 Marks",
            "VTU 10 Marks",
            "Detailed Explanation",
            "Point-wise Answer"
        ]
    )

    st.divider()

    st.subheader("⚡ Features")

    page = st.radio(
        "Choose feature",
        [
            "AI Chat",
            "Study Notes Generator",
            "MCQ Quiz Generator",
            "Study Planner",
            "Progress Tracker"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.write("💬 Total Questions:", len(st.session_state.messages) // 2)

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()


# =====================================
# MAIN HEADER
# =====================================

st.markdown(
    '<div class="main-title">🎓 Student Assistant AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">Your Smart Study Partner | Learn Smarter</div>',
    unsafe_allow_html=True
)

st.divider()

language = st.selectbox(
    "🌐 Select Answer Language",
    ["English", "Kannada", "Hindi"]
)

st.divider()


# =====================================
# AI CHAT
# =====================================

if page == "AI Chat":

    st.subheader("💬 Ask Your Academic Questions")

    st.caption(
        f"Subject: {subject} | Format: {answer_format}"
    )

    question = st.text_area(
        "Type your question",
        placeholder="Example: Explain Python with an example...",
        height=110
    )

    col1, col2 = st.columns(2)

    with col1:
        uploaded_image = st.file_uploader(
            "🖼️ Upload Image",
            type=["png", "jpg", "jpeg"],
            key="chat_image"
        )

    with col2:
        uploaded_pdf = st.file_uploader(
            "📄 Upload PDF",
            type=["pdf"],
            key="chat_pdf"
        )

    uploaded_audio = st.audio_input(
        "🎤 Record your question"
    )

    if st.button("🚀 Get Answer", use_container_width=True):

        if not question.strip() and not uploaded_image and not uploaded_pdf and not uploaded_audio:
            st.warning("Please enter a question or upload a file.")
            st.stop()

        prompt = f"""
You are Student Assistant AI, a helpful academic tutor.

Subject: {subject}
Answer language: {language}
Answer format: {answer_format}

Student question:
{question}

Instructions:
1. Explain in simple language.
2. Give examples wherever useful.
3. Use headings and points.
4. Follow VTU marks format when selected.
5. For 10 marks, provide a detailed answer.
6. Explain uploaded files if provided.
7. Support custom typed subjects.
"""

        attachments = []

        if uploaded_image:
            attachments.append(
                types.Part.from_bytes(
                    data=uploaded_image.getvalue(),
                    mime_type=uploaded_image.type
                )
            )

        if uploaded_pdf:
            attachments.append(
                types.Part.from_bytes(
                    data=uploaded_pdf.getvalue(),
                    mime_type="application/pdf"
                )
            )

        if uploaded_audio:
            attachments.append(
                types.Part.from_bytes(
                    data=uploaded_audio.getvalue(),
                    mime_type=uploaded_audio.type or "audio/wav"
                )
            )

        with st.spinner("🤖 Preparing your answer..."):

            try:
                answer = ask_ai(prompt, attachments)

                st.session_state.messages.append({
                    "role": "user",
                    "content": question or "Uploaded question"
                })

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

                st.success("Answer generated successfully!")

                st.subheader("📖 Your Answer")
                st.markdown(answer)

                st.download_button(
                    "⬇️ Download Answer",
                    data=answer,
                    file_name="student_answer.txt",
                    mime="text/plain"
                )

                try:
                    audio = make_voice(answer, language)
                    st.audio(audio, format="audio/mp3")
                except Exception as e:
                    st.info(f"Voice unavailable: {e}")

            except Exception as e:
                st.error("Could not generate answer.")
                st.code(str(e))

    if st.session_state.messages:

        st.divider()
        st.subheader("🕘 Previous Chat")

        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])


# =====================================
# STUDY NOTES GENERATOR
# =====================================

elif page == "Study Notes Generator":

    st.subheader("📚 AI Study Notes Generator")

    topic = st.text_input(
        "Enter topic",
        placeholder="Example: Python Functions"
    )

    note_type = st.selectbox(
        "Notes Type",
        [
            "Short Notes",
            "Detailed Notes",
            "VTU Exam Notes",
            "Important Points",
            "Last Minute Revision"
        ]
    )

    if st.button("✨ Generate Notes", use_container_width=True):

        if not topic.strip():
            st.warning("Enter a topic.")
        else:

            prompt = f"""
Create academic study notes.

Subject: {subject}
Topic: {topic}
Language: {language}
Notes type: {note_type}

Include:
1. Introduction
2. Important concepts
3. Definitions
4. Examples
5. Key points
6. Conclusion

Use simple language.
"""

            with st.spinner("Creating notes..."):

                try:
                    notes = ask_ai(prompt)

                    st.session_state.notes = notes

                    st.success("Notes generated!")
                    st.markdown(notes)

                except Exception as e:
                    st.error(str(e))

    if st.session_state.notes:

        st.download_button(
            "⬇️ Download Notes",
            data=st.session_state.notes,
            file_name="study_notes.txt",
            mime="text/plain"
        )


# =====================================
# MCQ QUIZ GENERATOR
# =====================================

elif page == "MCQ Quiz Generator":

    st.subheader("🧠 MCQ Quiz Generator")

    quiz_topic = st.text_input(
        "Enter quiz topic",
        placeholder="Example: DBMS Normalization"
    )

    number = st.selectbox(
        "Number of Questions",
        [5, 10, 15, 20]
    )

    difficulty = st.selectbox(
        "Difficulty",
        ["Easy", "Medium", "Hard"]
    )

    if st.button("🎯 Generate Quiz", use_container_width=True):

        if not quiz_topic.strip():
            st.warning("Enter a topic.")
        else:

            prompt = f"""
Create {number} multiple choice questions.

Subject: {subject}
Topic: {quiz_topic}
Difficulty: {difficulty}
Language: {language}

For every question provide:
- Question
- Four options A, B, C, D
- Correct answer
- Short explanation

Make questions educational and accurate.
"""

            with st.spinner("Generating quiz..."):

                try:
                    quiz = ask_ai(prompt)

                    st.session_state.quiz = quiz

                    st.success("Quiz generated!")
                    st.markdown(quiz)

                except Exception as e:
                    st.error(str(e))

    if st.session_state.quiz:

        st.download_button(
            "⬇️ Download Quiz",
            data=st.session_state.quiz,
            file_name="student_quiz.txt",
            mime="text/plain"
        )


# =====================================
# STUDY PLANNER
# =====================================

elif page == "Study Planner":

    st.subheader("📅 Personal Study Planner")

    task = st.text_input(
        "Enter study task",
        placeholder="Example: Complete DBMS Module 2"
    )

    if st.button("➕ Add Task"):

        if task.strip():
            st.session_state.study_tasks.append(task.strip())
            st.success("Task added!")
        else:
            st.warning("Enter a task.")

    st.divider()

    st.subheader("📋 Your Study Tasks")

    for i, item in enumerate(st.session_state.study_tasks):

        done = st.checkbox(
            item,
            key=f"task_{i}"
        )

        if done and item not in st.session_state.completed_tasks:
            st.session_state.completed_tasks.append(item)

        elif not done and item in st.session_state.completed_tasks:
            st.session_state.completed_tasks.remove(item)


# =====================================
# PROGRESS TRACKER
# =====================================

elif page == "Progress Tracker":

    st.subheader("📊 Learning Progress")

    total = len(st.session_state.study_tasks)
    completed = len(st.session_state.completed_tasks)
    pending = total - completed

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Tasks", total)
    col2.metric("Completed", completed)
    col3.metric("Pending", pending)

    if total > 0:

        progress = completed / total

        st.progress(progress)

        st.write(
            f"Your progress: {int(progress * 100)}%"
        )

    else:
        st.info("Add tasks in Study Planner to track progress.")


# =====================================
# FOOTER
# =====================================

st.divider()

st.markdown(
    "<center>🎓 Student Assistant AI | Smart Learning Made Simple</center>",
    unsafe_allow_html=True
)
