import streamlit as st
from engine import FAQEngine

st.set_page_config(page_title="Smart FAQ Bot", page_icon="❓", layout="centered")

# --- INIT ENGINE ---
@st.cache_resource
def get_engine():
    return FAQEngine()

eng = get_engine()

# --- INIT SESSION STATE ---
if "messages" not in st.session_state:
    st.session_state["messages"] = []

# --- PAGE TITLE ---
st.title("Smart FAQ Bot ❓🤖")
#st.caption("Ask me anything from the FAQ. If not found → Contact our support team 📧 support@gmail.com")

# --- CHAT HISTORY ---
for msg in st.session_state["messages"]:
    if msg["role"] == "user":
        st.chat_message("user").markdown(msg["content"])
    else:
        st.chat_message("assistant").markdown(msg["content"])

# --- CHAT INPUT (Enter = send, with Rocket icon) ---
user_input = st.chat_input("Type your message and press Enter... 🚀")

# --- HANDLE USER INPUT ---
if user_input and user_input.strip():
    # Add user message
    st.session_state["messages"].append({"role": "user", "content": user_input})

    # Generate bot response
    with st.spinner("Thinking..."):
        response = eng.answer(user_input)
        bot_reply = response["answer"]

    # Add bot reply
    st.session_state["messages"].append({"role": "assistant", "content": bot_reply})

    st.rerun()
