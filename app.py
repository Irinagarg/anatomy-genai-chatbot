import streamlit as st
import os
import google.generativeai as genai
import time
from streamlit_mic_recorder import mic_recorder
import speech_recognition as sr
import tempfile

# -----------------------------
# API KEY (SAFE HANDLING)
# -----------------------------
st.write("App refreshed 🚀")
try:
    api_key = st.secrets["GOOGLE_API_KEY"]
except:
    api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    st.error("❌ API Key not found. Please add it in Streamlit Secrets.")
    st.stop()

genai.configure(api_key=api_key)

# -----------------------------
# Page setup
# -----------------------------
st.set_page_config(
    page_title="🧠 Anatomy AI Tutor",
    page_icon="🧬",
    layout="wide"
)

# -----------------------------
# Sidebar
# -----------------------------
st.sidebar.title("Anatomy AI Tutor 🤖")
st.sidebar.markdown("""
Ask questions about **human anatomy** and get **AI explanations**.  
💡 Chat history is saved while the app is open.
""")

# -----------------------------
# Colors
# -----------------------------
user_color = st.sidebar.color_picker("Your chat color", "#FFD8A8")
ai_color = st.sidebar.color_picker("AI chat color", "#D8B4FE")

# -----------------------------
# Avatars
# -----------------------------
user_avatar = "https://i.imgur.com/1Q9Z1ZK.png"
ai_avatar = "https://i.imgur.com/qnTqTq5.png"

# -----------------------------
# Chat history
# -----------------------------
if "history" not in st.session_state:
    st.session_state.history = []

# -----------------------------
# Automatically pick a valid Gemini model (prefer -lite)
# -----------------------------
try:
    available_models = [
        m.name for m in genai.list_models()
        if hasattr(m, "supported_generation_methods") and "generateContent" in m.supported_generation_methods
    ]
    # Prefer a "lite" model first
    model_name = next((name for name in available_models if "lite" in name), available_models[0])
    model = genai.GenerativeModel(model_name)
    st.sidebar.success(f"✅ Using Gemini model: {model_name}")
except Exception as e:
    st.error(f"⚠️ Could not load Gemini model: {e}")
    st.stop()

# -----------------------------
# Suggested Questions
# -----------------------------
st.subheader("💡 Suggested Questions")
suggested_questions = [
    "Explain the structure of the human heart",
    "What are the functions of the liver?",
    "Describe the skeletal system",
    "Explain digestion step by step",
    "How does the nervous system work?"
]

cols = st.columns(len(suggested_questions))
for i, q in enumerate(suggested_questions):
    if cols[i].button(q):
        st.session_state.user_input = q

# -----------------------------
# 🎤 Voice Input
# -----------------------------
st.subheader("🎤 Voice Input")
audio = mic_recorder(
    start_prompt="🎙️ Start Recording",
    stop_prompt="⏹️ Stop Recording",
    key="recorder"
)

# -----------------------------
# Speech to text
# -----------------------------
def speech_to_text(audio_bytes):
    recognizer = sr.Recognizer()
    try:
        with tempfile.NamedTemporaryFile(delete=True, suffix=".wav") as tmp:
            tmp.write(audio_bytes)
            tmp.flush()
            with sr.AudioFile(tmp.name) as source:
                audio_data = recognizer.record(source)
                return recognizer.recognize_google(audio_data)
    except sr.UnknownValueError:
        return "❌ Could not understand audio"
    except sr.RequestError:
        return "⚠️ Speech service error"
    except Exception as e:
        return f"⚠️ Error: {e}"

if audio:
    voice_text = speech_to_text(audio["bytes"])
    st.success(f"🗣️ You said: {voice_text}")
    st.session_state.user_input = voice_text

# -----------------------------
# Text Input
# -----------------------------
user_input = st.text_input("Ask a question:")
if "user_input" in st.session_state:
    user_input = st.session_state.pop("user_input")

# -----------------------------
# Gemini Response with automatic retry on 429
# -----------------------------
def get_ai_response(prompt, max_retries=5):
    retry_seconds = 1
    attempts = 0
    while attempts < max_retries:
        try:
            response = model.generate_content(prompt)
            if response and hasattr(response, "text") and response.text:
                return response.text
            return "⚠️ No response generated. Try again."
        except Exception as e:
            err_msg = str(e)
            if "429" in err_msg:
                st.warning(f"⚠️ Rate limit hit. Retrying in {retry_seconds} seconds...")
                time.sleep(retry_seconds)
                retry_seconds *= 2  # exponential backoff
                attempts += 1
                continue
            return f"⚠️ ERROR: {e}"
    return "⚠️ Maximum retry attempts reached due to rate limits. Please try again later."

# -----------------------------
# Handle Input
# -----------------------------
if user_input:
    st.session_state.history.append({"role": "user", "content": user_input})
    reply = get_ai_response(user_input)
    st.session_state.history.append({"role": "assistant", "content": reply})

# -----------------------------
# Display Chat
# -----------------------------
for chat in st.session_state.history:
    if chat["role"] == "user":
        st.markdown(f"""
        <div style='display:flex; justify-content:flex-end; margin:5px'>
            <div style='background:{user_color}; padding:10px; border-radius:10px; max-width:70%'>{chat['content']}</div>
            <img src="{user_avatar}" width="40" style="border-radius:50%; margin-left:5px"/>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div style='display:flex; justify-content:flex-start; margin:5px'>
            <img src="{ai_avatar}" width="40" style="border-radius:50%; margin-right:5px"/>
            <div style='background:{ai_color}; padding:10px; border-radius:10px; max-width:70%'>{chat['content']}</div>
        </div>
        """, unsafe_allow_html=True)

# -----------------------------
# Scrollable chat
# -----------------------------
st.markdown("""
<style>
div[data-testid="stVerticalBlock"] {
    max-height: 600px;
    overflow-y: auto;
}
</style>
""", unsafe_allow_html=True)