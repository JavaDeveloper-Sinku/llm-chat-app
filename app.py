import os
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI
from config import BASE_URL, MODEL, MAX_TOKENS, SYSTEM_PROMPT
import db

load_dotenv()
db.init_db()

st.title("💬 My Chat AI")

client = OpenAI(base_url=BASE_URL, api_key=os.getenv("FREEAI_API_KEY"))

# Konsi chat khuli hai (None = abhi koi chat nahi, pehle message pe banegi)
if "chat_id" not in st.session_state:
    chats = db.list_chats()
    st.session_state.chat_id = chats[0]["id"] if chats else None

# ---------- Sidebar: chats ki list ----------
with st.sidebar:
    if st.button("➕ New Chat", use_container_width=True):
        st.session_state.chat_id = None
        st.rerun()

    st.divider()
    for chat in db.list_chats():
        col1, col2 = st.columns([5, 1])
        is_current = chat["id"] == st.session_state.chat_id
        label = ("▶ " if is_current else "") + chat["title"]
        if col1.button(label, key=f"open_{chat['id']}", use_container_width=True):
            st.session_state.chat_id = chat["id"]
            st.rerun()
        if col2.button("🗑️", key=f"del_{chat['id']}"):
            db.delete_chat(chat["id"])
            if st.session_state.chat_id == chat["id"]:
                st.session_state.chat_id = None
            st.rerun()

# ---------- Current chat ki baatein ----------
messages = db.get_messages(st.session_state.chat_id) if st.session_state.chat_id else []

for msg in messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ---------- Naya message ----------
if prompt := st.chat_input("Kuch poochho..."):
    with st.chat_message("user"):
        st.markdown(prompt)

    messages_to_send = (
        [{"role": "system", "content": SYSTEM_PROMPT}]
        + messages
        + [{"role": "user", "content": prompt}]
    )

    with st.chat_message("assistant"):
        try:
            stream = client.chat.completions.create(
                model=MODEL,
                max_tokens=MAX_TOKENS,
                messages=messages_to_send,
                stream=True,
            )

            def generate():
                for chunk in stream:
                    if chunk.choices and chunk.choices[0].delta.content:
                        yield chunk.choices[0].delta.content

            reply = st.write_stream(generate())

            # Reply aane ke baad hi chat banao aur save karo
            if st.session_state.chat_id is None:
                title = prompt[:30] + ("..." if len(prompt) > 30 else "")
                st.session_state.chat_id = db.create_chat(title)

            db.add_message_pair(st.session_state.chat_id, prompt, reply)
            st.rerun()  # sidebar mein nayi chat dikhane ke liye
        except Exception as e:
            st.error(f"Error: {e}")