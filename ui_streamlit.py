import re
import streamlit as st
from engine import FAQEngine

# ---- CONFIG ----
st.set_page_config(page_title="Smart FAQ Bot", page_icon="❓", layout="centered")
SUPPORT_EMAIL = "support@example.com"
SUPPORT_LINK = f"[{SUPPORT_EMAIL}](mailto:{SUPPORT_EMAIL})"
FALLBACK_MSG = (
    f"Sorry, I couldn’t find a precise answer to that.\n\n"
    f"Please contact our support team at {SUPPORT_LINK} and we’ll assist you."
)

# ---- INIT ENGINE ----
@st.cache_resource
def get_engine():
    return FAQEngine()

eng = get_engine()

# ---- INIT SESSION STATE ----
if "messages" not in st.session_state:
    st.session_state["messages"] = []

# ---- PAGE TITLE ----
st.title("Smart FAQ Bot ❓🤖")
st.caption(f"If your question isn’t covered, reach us at {SUPPORT_LINK}")

# ---- CHAT HISTORY ----
for msg in st.session_state["messages"]:
    if msg["role"] == "user":
        st.chat_message("user").markdown(msg["content"])
    else:
        st.chat_message("assistant").markdown(msg["content"])

# ---- HELPERS ----
def is_unknown(text: str) -> bool:
    if not isinstance(text, str):
        return True
    t = text.strip().lower().replace("’", "'")
    if not t:
        return True
    # Normalize whitespace
    t = re.sub(r"\s+", " ", t)
    triggers = [
        "i don't know", "idk", "not sure", "no idea",
        "cannot find", "can't find", "didn't find",
        "not found", "no match", "outside scope",
        "unable to answer", "sorry i don't know"
    ]
    return any(k in t for k in triggers)

# ---- CHAT INPUT ----
user_input = st.chat_input("Type your message and press Enter... 🚀")

# ---- HANDLE USER INPUT ----
if user_input and user_input.strip():
    st.session_state["messages"].append({"role": "user", "content": user_input})

    # Generate bot response safely + fallback
    try:
        with st.spinner("Thinking..."):
            response = eng.answer(user_input)
    except Exception:
        bot_reply = ""
    else:
        # Support both dict and plain-string returns
        if isinstance(response, dict):
            bot_reply = response.get("answer") or ""
            # Optional: honor explicit flags if your engine sets them
            if response.get("found") is False:
                bot_reply = ""
        else:
            bot_reply = str(response or "")

    if is_unknown(bot_reply):
        bot_reply = FALLBACK_MSG

    st.session_state["messages"].append({"role": "assistant", "content": bot_reply})
    st.rerun()
