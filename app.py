import streamlit as st
import google.generativeai as genai
from dotenv import load_dotenv
from pypdf import PdfReader
from docx import Document
import os

# --------------------------
# Gemini Setup
# --------------------------

load_dotenv()

genai.configure(
    api_key=os.getenv("GEMINI_API_KEY")
)

model = genai.GenerativeModel("gemini-2.5-flash")

# --------------------------
# Page Config
# --------------------------

st.set_page_config(
    page_title="AI Career Mentor",
    page_icon="🚀",
    layout="wide"
)

# --------------------------
# Session State
# --------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "document_text" not in st.session_state:
    st.session_state.document_text = ""

if "profile" not in st.session_state:
    st.session_state.profile = ""

# --------------------------
# Helper Functions
# --------------------------

def read_pdf(file):
    text = ""
    pdf = PdfReader(file)

    for page in pdf.pages:
        try:
            text += page.extract_text() + "\n"
        except:
            pass

    return text


def read_docx(file):
    doc = Document(file)

    text = "\n".join(
        [paragraph.text for paragraph in doc.paragraphs]
    )

    return text


# --------------------------
# Sidebar
# --------------------------

with st.sidebar:

    st.title("📂 Documents")

    uploaded_files = st.file_uploader(
        "Upload Resume / Certificates",
        type=["pdf", "docx", "txt"],
        accept_multiple_files=True
    )

    if uploaded_files:

        all_text = ""

        for file in uploaded_files:

            try:

                if file.name.endswith(".pdf"):
                    all_text += read_pdf(file)

                elif file.name.endswith(".docx"):
                    all_text += read_docx(file)

                elif file.name.endswith(".txt"):
                    all_text += str(file.read(), "utf-8")

            except:
                pass

        st.session_state.document_text = all_text

        st.success(
            f"{len(uploaded_files)} document(s) loaded"
        )

    if st.button("🗑 Clear Chat"):

        st.session_state.messages = []

        st.rerun()

# --------------------------
# Main UI
# --------------------------

st.title("🚀 AI Career Mentor")

st.markdown(
    "Upload your resume, internship certificates, NPTEL certificates and chat with your AI mentor."
)

# --------------------------
# First Time Profile Setup
# --------------------------

with st.expander("🎯 Career Profile", expanded=True):

    skills = st.text_area(
        "Skills",
        placeholder="Python, React, Node.js, MongoDB"
    )

    domain = st.selectbox(
        "Career Domain",
        [
            "AI/ML",
            "Data Science",
            "Full Stack",
            "Cyber Security",
            "Cloud Computing",
            "Mobile Development"
        ]
    )

    experience = st.selectbox(
        "Experience",
        [
            "Beginner",
            "Intermediate",
            "Advanced"
        ]
    )

    goal = st.text_input(
        "Career Goal",
        placeholder="Become AI Engineer"
    )

    if st.button(
        "🚀 Generate Career Plan",
        key="career_plan_btn"
    ):

        profile = f"""
Skills:
{skills}

Domain:
{domain}

Experience:
{experience}

Goal:
{goal}
"""

        st.session_state.profile = profile

        prompt = f"""
You are an expert Career Mentor.

Student Profile:

{profile}

Uploaded Documents:

{st.session_state.document_text}

Generate:

1. Best Internship Roles
2. Recommended Projects
3. Certifications
4. 30 Day Roadmap
5. Interview Preparation
6. Resume Improvements
7. Career Advice

Give detailed guidance.
"""

        response = model.generate_content(prompt)

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": response.text
            }
        )

# --------------------------
# Chat History
# --------------------------

for msg in st.session_state.messages:

    with st.chat_message(msg["role"]):

        st.markdown(msg["content"])

# --------------------------
# Chat Input
# --------------------------

user_input = st.chat_input(
    "Ask anything about internships, certificates, placements, projects..."
)

if user_input:

    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_input
        }
    )

    with st.chat_message("user"):
        st.markdown(user_input)

    history = ""

    for msg in st.session_state.messages:

        history += f"""
{msg['role']}:
{msg['content']}
"""

    prompt = f"""
You are a professional AI Career Mentor.

Student Profile:

{st.session_state.profile}

Uploaded Documents Content:

{st.session_state.document_text}

Conversation History:

{history}

Current User Question:

{user_input}

Instructions:

- Use uploaded certificates.
- Use uploaded internship documents.
- Use uploaded resume.
- Give personalized advice.
- Be practical.
- Suggest internships.
- Suggest projects.
- Suggest improvements.
"""

    with st.spinner("Thinking..."):

        response = model.generate_content(prompt)

        answer = response.text

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": answer
            }
        )

        with st.chat_message("assistant"):
            st.markdown(answer)