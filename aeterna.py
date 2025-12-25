import streamlit as st
import os
import threading
from dotenv import load_dotenv
from groq import Groq
from langchain_groq import ChatGroq
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate

# --- SAFE VOICE OUTPUT ---
def speak(text):
    def _run():
        try:
            import pyttsx3
            engine = pyttsx3.init()
            engine.setProperty('rate', 160)
            engine.say(text)
            engine.runAndWait()
        except:
            pass
    t = threading.Thread(target=_run)
    t.start()

# 1. LOAD KEYS
load_dotenv()

# 2. PAGE CONFIG
st.set_page_config(page_title="DINESH: OMEGA", page_icon="💠", layout="wide")

# 3. HIGH-VISIBILITY UI
st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Rajdhani:wght@400;600&display=swap');
        .stApp { background-color: #000000; color: #FFFFFF; }
        h1, h2, h3 { font-family: 'Orbitron', sans-serif !important; color: #00FFFF; text-shadow: 0 0 15px #00FFFF; }
        p, div, li, span, label { font-family: 'Rajdhani', sans-serif; font-size: 18px; color: #E0E0E0 !important; }
        /* GLOWING INPUT BOXES */
        .stTextInput > div > div > input { background-color: #111 !important; color: #00FF94 !important; border: 2px solid #00FFFF !important; border-radius: 10px; }
        div[data-testid="user-message"] { background: rgba(0, 255, 148, 0.15); border-left: 5px solid #00FF94; }
    </style>
""", unsafe_allow_html=True)

# 4. SIDEBAR
with st.sidebar:
    st.title("💠 OMEGA")
    st.caption("ARCHITECT: DINESH PERABATHULA")
    model_choice = st.radio("NEURAL LINK:", ["GROQ (Llama 3.3)", "GEMINI (Google)"])
    if st.button("🔴 WIPE MEMORY"):
        st.session_state.messages = []
        st.rerun()

# 5. HEADER
st.markdown("## // DINESH : OMEGA \\\\")
st.markdown("##### THE FINAL GENERATION INTELLIGENCE")

# 6. CHAT HISTORY
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# --- INPUTS ---
final_prompt = None

# A. VOICE INPUT (Native Browser Mic)
audio_val = st.audio_input("🎙️ ACTIVATE VOICE COMMAND")

# B. TEXT INPUT
text_val = st.chat_input("OR TYPE SECURE COMMAND...")

# LOGIC
groq_key = os.getenv("GROQ_API_KEY")
gemini_key = os.getenv("GOOGLE_API_KEY")

if groq_key:
    # 1. HANDLE VOICE
    if audio_val:
        if "last_audio" not in st.session_state or st.session_state.last_audio != audio_val:
            st.session_state.last_audio = audio_val
            with st.spinner("🎧 Transcribing Neural Voice..."):
                try:
                    client = Groq(api_key=groq_key)
                    transcription = client.audio.transcriptions.create(
                        file=("audio.wav", audio_val, "audio/wav"),
                        model="whisper-large-v3", response_format="json", language="en"
                    )
                    final_prompt = transcription.text
                    st.toast(f"HEARD: {final_prompt}", icon="👂")
                except Exception as e:
                    st.error(f"TRANSCRIPTION ERROR: {e}")

    # 2. HANDLE TEXT
    if text_val:
        final_prompt = text_val

    # 3. GENERATE ANSWER
    if final_prompt:
        st.session_state.messages.append({"role": "user", "content": final_prompt})
        with st.chat_message("user"):
            st.markdown(final_prompt)

        with st.chat_message("assistant"):
            box = st.empty()
            box.markdown("`// OMEGA IS CALCULATING...`")
            try:
                llm = None
                if "GROQ" in model_choice:
                    llm = ChatGroq(model="llama-3.3-70b-versatile", api_key=groq_key)
                elif "GEMINI" in model_choice and gemini_key:
                    llm = ChatGoogleGenerativeAI(model="gemini-pro", google_api_key=gemini_key)

                if llm:
                    chain = ChatPromptTemplate.from_template("You are DINESH: OMEGA. Answer this: {q}. Be concise and futuristic. Signature: '// ARCHITECT: DINESH PERABATHULA'") | llm
                    ans = chain.invoke({"q": final_prompt}).content
                    box.markdown(ans)
                    st.session_state.messages.append({"role": "assistant", "content": ans})
                    speak(ans)
            except Exception as e:
                st.error(f"NEURAL ERROR: {e}")