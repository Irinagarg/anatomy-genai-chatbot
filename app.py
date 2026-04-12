import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv
from streamlit_mic_recorder import mic_recorder
import speech_recognition as sr
import tempfile

load_dotenv()

# ─────────────────────────────
# Page setup
# ─────────────────────────────
st.set_page_config(
    page_title="🧠 Anatomy AI Tutor",
    page_icon="🧬",
    layout="wide"
)

# ─────────────────────────────
# Sidebar
# ─────────────────────────────
st.sidebar.title("Anatomy AI Tutor 🤖")
st.sidebar.markdown("""
Ask questions about **human anatomy** and get **AI explanations**.  

💡 Your chat history is saved while the app is open.
""")

user_color = st.sidebar.color_picker("Your chat color", "#FFD8A8")
ai_color   = st.sidebar.color_picker("AI chat color",   "#D8B4FE")

st.sidebar.markdown("---")
st.sidebar.subheader("🎨 Bot Theme")
bot_color    = st.sidebar.color_picker("Bot accent color", "#7c6bff")
theme_mode   = st.sidebar.selectbox("Theme mode", ["dark", "light"], index=0)
font_family  = st.sidebar.selectbox("Font", ["inter", "rubik", "ibm", "fira"], index=0)
radius       = st.sidebar.slider("Border radius", 0.5, 4.0, 2.0, step=0.5)
variant      = st.sidebar.selectbox("Variant", ["solid", "soft"], index=1)

# ─────────────────────────────
# Suggested Questions
# ─────────────────────────────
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

# ─────────────────────────────
# 🎤 Voice Input
# ─────────────────────────────
st.subheader("🎤 Voice Input")
audio = mic_recorder(
    start_prompt="🎙️ Start Recording",
    stop_prompt="⏹️ Stop Recording",
    key="recorder"
)

def speech_to_text(audio_bytes):
    recognizer = sr.Recognizer()
    with tempfile.NamedTemporaryFile(delete=True, suffix=".wav") as tmp:
        tmp.write(audio_bytes)
        tmp.flush()
        with sr.AudioFile(tmp.name) as source:
            audio_data = recognizer.record(source)
            try:
                return recognizer.recognize_google(audio_data)
            except sr.UnknownValueError:
                return "❌ Could not understand audio"
            except sr.RequestError:
                return "⚠️ Speech service error"

if audio:
    voice_text = speech_to_text(audio["bytes"])
    st.success(f"🗣️ You said: {voice_text}")

# ─────────────────────────────
# 💬 Botpress Chat
# ─────────────────────────────
st.subheader("💬 Ask the Anatomy Bot")

# Build the HTML with the chosen colors injected via Python f-string
botpress_html = f"""
<!DOCTYPE html>
<html>
<head>
  <style>
    *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{
      width: 100%;
      height: 100%;
      overflow: hidden;
      background: transparent;
    }}
    #bp-container {{
      position: relative;
      width: 100%;
      height: 650px;
    }}
    .bpFab {{ display: none !important; }}
    .bpWebchat {{
      position: absolute !important;
      top: 0 !important; left: 0 !important;
      right: 0 !important; bottom: 0 !important;
      width: 100% !important;
      height: 100% !important;
      max-height: 100% !important;
      border-radius: 0 !important;
    }}
  </style>
</head>
<body>
  <div id="bp-container">
    <script src="https://cdn.botpress.cloud/webchat/v3.6/inject.js"></script>
    <script src="https://files.bpcontent.cloud/2026/04/12/09/20260412092420-WUOOL0KC.js"></script>
    <script>
      window.botpress.on("webchat:initialized", function () {{

        // Apply theme settings picked in the Streamlit sidebar
        window.botpress.config({{
          configuration: {{
            color:          "{bot_color}",
            themeMode:      "{theme_mode}",
            fontFamily:     "{font_family}",
            radius:         {radius},
            variant:        "{variant}",
            showPoweredBy:  false,
            footer:         "",
            additionalStylesheet: `
              .bpPoweredBy {{ display: none !important; }}
              .bpFooter    {{ display: none !important; }}
              [class*="PoweredBy"] {{ display: none !important; }}
              [class*="powered"]   {{ display: none !important; }}
            `
          }}
        }});

        window.botpress.open();
      }});
    </script>
  </div>
</body>
</html>
"""

components.html(botpress_html, height=670)
