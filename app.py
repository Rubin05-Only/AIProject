import streamlit as st
import requests
import base64

# ================= PAGE CONFIG =================
st.set_page_config(
    page_title="Physics Problem Solver AI",
    page_icon="🧲",
    layout="centered"
)

# ================= CONFIG =================
GEMINI_API_KEY = "AIzaSyD1yBRlAND_bwPe5RPz3EGSXAX9921qPuw"

TEXT_URL = (
    "https://generativelanguage.googleapis.com/v1/models/"
    f"gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"
)

VISION_URL = (
    "https://generativelanguage.googleapis.com/v1/models/"
    f"gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"
)

SYSTEM_PROMPT = """
You are a Physics Problem Solver AI.

Rules:
1. Only answer physics-related questions.
2. If the question is NOT physics, reply:
   "Maaf, saya hanya dapat membantu soal fisika."
3. Always structure answers as:
   - Known
   - Asked
   - Formula
   - Solution Steps
   - Final Answer
4. Use correct physics reasoning.
"""

# ================= CSS (HIGH CONTRAST) =================
st.markdown("""
<style>

/* ---------- GLOBAL ---------- */
html, body {
    font-family: 'Inter', 'Segoe UI', sans-serif;
}

/* ---------- USER CHAT ---------- */
.chat-user {
    background: linear-gradient(135deg, #2563EB, #1D4ED8);
    color: #F9FAFB;
    padding: 14px 16px;
    border-radius: 14px 14px 4px 14px;
    margin: 14px 0 14px auto;
    max-width: 80%;
    font-size: 15px;
    line-height: 1.6;
    box-shadow: 0 6px 20px rgba(37, 99, 235, 0.25);
}

/* ---------- AI CHAT ---------- */
.chat-ai {
    background: linear-gradient(135deg, #0F172A, #020617);
    color: #F8FAFC;
    padding: 16px 18px;
    border-radius: 14px 14px 14px 4px;
    margin: 14px auto 14px 0;
    max-width: 85%;
    font-size: 15px;
    line-height: 1.7;
    box-shadow: 0 6px 22px rgba(2, 6, 23, 0.45);
}

/* ---------- SECTION TITLES ---------- */
h1, h2, h3 {
    letter-spacing: -0.3px;
}

/* ---------- BUTTON ---------- */
.stButton>button {
    background: linear-gradient(135deg, #22C55E, #16A34A);
    color: white;
    border: none;
    padding: 0.6em 1.2em;
    border-radius: 10px;
    font-weight: 600;
    transition: transform 0.15s ease, box-shadow 0.15s ease;
}

.stButton>button:hover {
    transform: translateY(-1px);
    box-shadow: 0 8px 24px rgba(34, 197, 94, 0.35);
}

/* ---------- TEXT AREA ---------- */
textarea {
    border-radius: 10px !important;
    font-size: 15px !important;
}

/* ---------- FILE UPLOADER ---------- */
section[data-testid="stFileUploader"] {
    border-radius: 12px;
    padding: 10px;
    background-color: #020617;
}

/* ---------- DIVIDER ---------- */
hr {
    margin: 35px 0;
    border: none;
    height: 1px;
    background: linear-gradient(
        to right,
        transparent,
        #334155,
        transparent
    );
}

</style>
""", unsafe_allow_html=True)

# ================= SIDEBAR =================
with st.sidebar:
    st.title("⚙️ Settings")
    mode = st.radio("Explanation Mode", ["Quick", "Detailed"])
    if st.button("🗑 Reset Conversation"):
        st.session_state.history = []
        st.rerun()

# ================= STATE =================
if "history" not in st.session_state:
    st.session_state.history = []

# ================= MAIN TITLE =================
st.title("🧠 PhysicsGen: Chatbot for Solving and Explaining Physics Problems")
st.caption("Solve physics problems using text or image input")

# ================= INPUT SECTION =================
st.markdown("### ✏️ Enter Physics Problem")

question = st.text_area(
    "",
    placeholder="Contoh: Dua benda bermassa 4 kg dan 1 kg dihubungkan dengan tali melalui katrol..."
)

st.markdown("### 📷 Upload Image (Optional)")
image = st.file_uploader(
    "Upload soal fisika (jpg / png)",
    type=["jpg", "png"],
    label_visibility="collapsed"
)

# ================= SOLVE BUTTON =================
if st.button("🚀 Solve Physics Problem", use_container_width=True):

    if question.strip() == "":
        st.warning("Masukkan soal fisika terlebih dahulu.")
    else:
        prompt = f"""
{SYSTEM_PROMPT}
Explanation Mode: {mode}

Conversation History:
{st.session_state.history}

User Question:
{question}
"""

        payload = {
            "contents": [
                {"parts": [{"text": prompt}]}
            ]
        }

        response = requests.post(TEXT_URL, json=payload)
        data = response.json()

        answer = data["candidates"][0]["content"]["parts"][0]["text"]

        st.session_state.history.append(("user", question))
        st.session_state.history.append(("ai", answer))

# ================= IMAGE PROCESS =================
if image:
    img_bytes = image.read()
    img_base64 = base64.b64encode(img_bytes).decode()

    payload = {
        "contents": [
            {
                "parts": [
                    {"text": SYSTEM_PROMPT},
                    {
                        "inlineData": {
                            "mimeType": image.type,
                            "data": img_base64
                        }
                    }
                ]
            }
        ]
    }

    response = requests.post(VISION_URL, json=payload)
    data = response.json()

    answer = data["candidates"][0]["content"]["parts"][0]["text"]
    st.session_state.history.append(("ai", answer))

# ================= CHAT HISTORY =================
st.markdown("---")
st.markdown("## 💬 Conversation")

for role, msg in st.session_state.history:
    if role == "user":
        st.markdown(
            f"<div class='chat-user'>🧑 {msg}</div>",
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            f"<div class='chat-ai'>🤖 {msg}</div>",
            unsafe_allow_html=True
        )
