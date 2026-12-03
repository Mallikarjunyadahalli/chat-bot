import streamlit as st
from backend import app, retrive_all_threads
from langchain_core.messages import HumanMessage, AIMessage, AIMessageChunk
import uuid

import os
import sqlite3
import tempfile

st.set_page_config(page_title="KLS Gogte BOT", page_icon="🎓")


# ******************************** UTILITY FUNCTIONS ********************************
def generate_thread_id():
    return str(uuid.uuid4())


def make_title(text):
    """Create a short sidebar title from a message."""
    return text[:30] + ("..." if len(text) > 30 else "")


def reset_chat():
    """Start a new empty chat."""
    st.session_state.thread_id = generate_thread_id()
    st.session_state.message_history = []


def add_thread(thread_id, first_message):
    """Save a conversation in the sidebar, titled by its first message."""
    if thread_id not in st.session_state.chat_threads:
        st.session_state.chat_threads.append(thread_id)
        st.session_state.chat_titles[thread_id] = make_title(first_message)


def load_conversation(thread_id):
    """Read the old messages of a thread from the LangGraph checkpointer."""
    state = app.get_state(config={"configurable": {"thread_id": thread_id}})
    history = []
    for msg in state.values.get("messages", []):
        if isinstance(msg, HumanMessage):
            history.append({"role": "user", "content": msg.content})
        elif isinstance(msg, AIMessage) and msg.content:
            history.append({"role": "ai", "content": msg.content})
    return history


def load_saved_threads():
    """Load saved thread IDs and titles from the database, oldest first."""
    threads = []
    for thread_id in retrive_all_threads():
        state = app.get_state(config={"configurable": {"thread_id": thread_id}})
        messages = state.values.get("messages", [])
        first = next((m.content for m in messages if isinstance(m, HumanMessage)), None)
        if first:
            threads.append((state.created_at, thread_id, make_title(first)))

    threads.sort()  # sorted by last activity
    ids = [thread_id for _, thread_id, _ in threads]
    titles = {thread_id: title for _, thread_id, title in threads}
    return ids, titles


# ********************************** SESSION STATE **********************************
if "message_history" not in st.session_state:
    st.session_state.message_history = []

if "thread_id" not in st.session_state:
    st.session_state.thread_id = generate_thread_id()

if "chat_threads" not in st.session_state:
    st.session_state.chat_threads, st.session_state.chat_titles = load_saved_threads()


# ************************************* SIDEBAR *************************************
st.sidebar.title("GIT Bot")

if st.sidebar.button("➕ New Chat", use_container_width=True):
    reset_chat()

st.sidebar.header("My Conversations")

# Newest chat on top
for thread_id in reversed(st.session_state.chat_threads):
    is_active = thread_id == st.session_state.thread_id
    if st.sidebar.button(
        st.session_state.chat_titles[thread_id],
        key=thread_id,
        use_container_width=True,
        type="primary" if is_active else "secondary",
    ):
        st.session_state.thread_id = thread_id
        st.session_state.message_history = load_conversation(thread_id)
        st.rerun()


# ********************************** ADMIN DOWNLOAD *********************************
def get_db_copy():
    """Make a complete copy of the database, including recent changes."""
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "copy.db")
        source = sqlite3.connect("chatbot.db")
        target = sqlite3.connect(path)
        source.backup(target)
        source.close()
        target.close()
        with open(path, "rb") as f:
            return f.read()


password = st.sidebar.text_input("Admin password", type="password")

if password and password == st.secrets.get("ADMIN_PASSWORD"):
    st.sidebar.download_button("⬇️ Download database", get_db_copy(), "chatbot.db")

# ************************************ MAIN CHAT ************************************
st.header("🧠 KLS Gogte CHAT-BOT")
st.caption("Ask anything to get accurate answer.")

for message in st.session_state.message_history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

user_input = st.chat_input("Ask anything...")

if user_input:
    add_thread(st.session_state.thread_id, user_input)

    st.session_state.message_history.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    config = {"configurable": {"thread_id": st.session_state.thread_id}}

    with st.chat_message("ai"):
        with st.spinner("Thinking..."):
            response = st.write_stream(
                chunk.content
                for chunk, metadata in app.stream(
                    {"messages": [HumanMessage(content=user_input)]},
                    config=config,
                    stream_mode="messages",
                )
                if isinstance(chunk, AIMessageChunk)
            )

    st.session_state.message_history.append({"role": "ai", "content": response})
    st.rerun()  # refresh the sidebar so a new chat appears immediately