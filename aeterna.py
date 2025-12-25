import streamlit as st
import os
from langchain_groq import ChatGroq
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate

# 1. PAGE SETUP (Clean & Simple)
st.set_page_config(page_title="Dinesh AI", page_icon="🤖", layout="centered")

# 2. TITLE
st.title("Dinesh AI Assistant")
st.caption("Powered by Groq & Google Gemini")

# 3. SIDEBAR (Settings)
with st.sidebar:
    st.header("Settings")
    model_option = st.selectbox(
        "Choose AI Model:",
        ("Groq (Llama 3 - Fast)", "Gemini (Google - Smart)")
    )
    if st.button("Clear Chat History"):
        st.session_state.messages = []
        st.rerun()

# 4. CHAT HISTORY (Memory)
if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 5. INPUT BOX
prompt = st.chat_input("Type your message here...")

# 6. LOGIC
if prompt:
    # Show User Message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Get API Keys from Secrets
    groq_key = st.secrets.get("GROQ_API_KEY")
    google_key = st.secrets.get("GOOGLE_API_KEY")

    # Generate Response
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        
        try:
            llm = None
            if "Groq" in model_option:
                if not groq_key:
                    st.error("Error: Groq API Key is missing.")
                else:
                    llm = ChatGroq(model="llama-3.3-70b-versatile", api_key=groq_key)
            else:
                if not google_key:
                    st.error("Error: Google API Key is missing.")
                else:
                    llm = ChatGoogleGenerativeAI(model="gemini-pro", google_api_key=google_key)

            if llm:
                # Simple Prompt
                chain = ChatPromptTemplate.from_template("You are a helpful AI assistant. Answer this: {question}") | llm
                response = chain.invoke({"question": prompt})
                result = response.content
                
                message_placeholder.markdown(result)
                st.session_state.messages.append({"role": "assistant", "content": result})
        
        except Exception as e:
            st.error(f"An error occurred: {e}")
