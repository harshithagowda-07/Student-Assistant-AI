import streamlit as st
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

st.set_page_config(
    page_title="Student Assistant AI",
    page_icon="🎓",
    layout="centered"
)

API_KEY = os.getenv("GEMINI_API_KEY")

# ---------------- PROFESSIONAL DESIGN ----------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

* {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: linear-gradient(135deg, #F3F5FF 0%, #F8F7FF 50%, #EDF5FF 100%);
    color: #172554;
}

header {visibility: hidden;}

.block-container {
    max-width: 900px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

.hero {
    background: linear-gradient(120deg, #142B59, #3155A4, #6854B8);
    padding: 34px 30px;
    border-radius: 22px;
    color: white;
    box-shadow: 0 12px 30px rgba(37, 60, 120, 0.20);
    margin-bottom: 30px;
}

.hero-tag {
    color: #C9D8FF;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 2px;
    margin-bottom: 12px;
}

.hero h1 {
    font-size: 32px;
    font-weight: 800;
    color: white;
    line-height: 1.25;
    margin: 0;
}

.hero p {
    color: #E0E8FF;
    font-size: 14px;
    margin-top: 12px;
    margin-bottom: 0;
}

.section-heading {
    font-size: 21px;
    font-weight: 750;
    color: #1B3264;
    margin-bottom: 5px;
}

.section-subtitle {
    font-size: 13px;
    color: #71809E;
    margin-bottom: 16px;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255,255,255,0.92);
    border: 1px solid #E0E6F5;
    border-radius: 18px;
    box-shadow: 0 7px 24px rgba(35, 55, 100, 0.07);
}

.stTextInput input {
    background: #F8FAFF !important;
    color: #172554 !important;
    border: 1px solid #D8E1F3 !important;
    border-radius: 11px !important;
    min-height: 48px;
}

.stTextInput input:focus {
    border-color: #496CC2 !important;
    box-shadow: 0 0 0 2px #DCE5FF !important;
}

.stButton button {
    background: linear-gradient(100deg, #3155A4, #6554B8);
    color: white !important;
    border: none;
    border-radius: 11px;
    min-height: 48px;
    font-weight: 700;
    transition: 0.2s;
}

.stButton button:hover {
    background: linear-gradient(100deg, #24458D, #5140A4);
    border: none;
    color: white !important;
}

.answer-card {
    background: white;
    border: 1px solid #DFE6F5;
    border-left: 5px solid #536CC0;
    padding: 22px;
    border-radius: 15px;
    margin-top: 20px;
    box-shadow: 0 6px 20px rgba(35, 55, 100, 0.06);
    color: #24365B;
}

.answer-heading {
    color: #28488E;
    font-size: 21px;
    font-weight: 750;
    margin-bottom: 12px;
}

.footer {
    text-align: center;
    color: #8995AF;
    font-size: 12px;
    margin-top: 40px;
    padding: 15px;
}

.stCaption {
    color: #71809E !important;
}

</style>
""", unsafe_allow_html=True)


# ---------------- HEADER ----------------

st.markdown("""
<div class="hero">
    <div class="hero-tag">✦ YOUR AI LEARNING COMPANION</div>
    <h1>Welcome to Your<br>Smart Study Space</h1>
    <p>Learn smarter. Understand better. Grow faster.</p>
</div>
""", unsafe_allow_html=True)


# ---------------- QUESTION BOX ----------------

st.markdown("""
<div class="section-heading">Ask Your Academic Questions</div>
<div class="section-subtitle">
Get clear explanations and smart answers for your studies.
</div>
""", unsafe_allow_html=True)


with st.container(border=True):

    question = st.text_input(
        "Question",
        placeholder="Type your academic question here...",
        label_visibility="collapsed"
    )

    st.markdown(
        "<p style='font-size:12px;color:#71809E;margin-top:8px;'>"
        "📎 Attach an image or 🎤 record your question"
        "</p>",
        unsafe_allow_html=True
    )

    image_col, voice_col = st.columns(2)

    with image_col:
        photo = st.file_uploader(
            "📎 Image",
            type=["jpg", "jpeg", "png"],
            label_visibility="collapsed"
        )

    with voice_col:
        audio = st.audio_input(
            "🎤 Voice",
            label_visibility="collapsed"
        )

    with st.expander("📄 Attach PDF Notes (Optional)"):
        pdf = st.file_uploader(
            "Choose PDF",
            type=["pdf"],
            label_visibility="collapsed"
        )

    ask_button = st.button(
        "✦  Ask Student Assistant",
        use_container_width=True
    )


# ---------------- IMAGE PREVIEW ----------------

if photo:
    st.image(photo, caption="Attached Image", use_container_width=True)

if audio:
    st.audio(audio)


# ---------------- AI RESPONSE ----------------

if ask_button:

    if not API_KEY:
        st.error("API key not found. Please check your .env file.")

    elif not question.strip() and not photo and not audio and not pdf:
        st.warning("Please enter a question or attach a file.")

    else:
        try:
            client = genai.Client(api_key=API_KEY)

            prompt = """
You are Student Assistant AI, a professional academic study partner.

Your job is to help students understand academic subjects.

Instructions:
1. Give accurate and clear answers.
2. Explain concepts in simple language.
3. Give examples wherever useful.
4. Use headings and bullet points for long answers.
5. Help engineering students with technical subjects.
6. If the student asks in Kannada, answer in Kannada.
7. If the student asks in English, answer in simple English.
8. Read questions from uploaded images and PDFs.
9. Understand voice questions and answer them.
10. Be friendly, professional and educational.
"""

            contents = [prompt]

            if question.strip():
                contents.append("Student question: " + question)

            if photo:
                contents.append(
                    types.Part.from_bytes(
                        data=photo.getvalue(),
                        mime_type=photo.type
                    )
                )

            if audio:
                contents.append(
                    types.Part.from_bytes(
                        data=audio.getvalue(),
                        mime_type=audio.type or "audio/wav"
                    )
                )

            if pdf:
                contents.append(
                    types.Part.from_bytes(
                        data=pdf.getvalue(),
                        mime_type="application/pdf"
                    )
                )

            with st.spinner("✦ Student Assistant is preparing your answer..."):

                response = client.models.generate_content(
                    model="gemini-3.5-flash",
                    contents=contents
                )

            if response.text:
                st.markdown("""
                <div class="answer-heading">✦ Your AI Answer</div>
                """, unsafe_allow_html=True)

                st.markdown(
                    '<div class="answer-card">',
                    unsafe_allow_html=True
                )

                st.markdown(response.text)

                st.markdown("</div>", unsafe_allow_html=True)

            else:
                st.warning("No text answer received. Please try again.")

        except Exception as e:
            st.error("Something went wrong. Please check your API setup.")
            st.caption(str(e))


# ---------------- FOOTER ----------------

st.markdown("""
<div class="footer">
    STUDENT ASSISTANT AI &nbsp; | &nbsp; SMART STUDY PARTNER<br>
    Designed for Smarter Learning ✦
</div>
""", unsafe_allow_html=True)