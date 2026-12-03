import streamlit as st 
from backend import app
from langchain_core.messages import HumanMessage
import uuid

# ********************************************** UTILITY FUNCTION *************************************************88
def generate_thread_id():
    thread_id = uuid.uuid4()
    return thread_id

st.set_page_config(
    page_title="KLS Gogte BOT",
    page_icon="🎓"
)

st.header("🧠 KLS Gogte CHAT-BOT")
st.caption("Ask anything to get accurate answer.")


# *********************************************** SESSION STATE *********************************************************
if "message_history" not in st.session_state:
    st.session_state.message_history = []
    
if "thread_id" not in st.session_state:
    st.session_state.thread_id = generate_thread_id()
    
    
# *********************************************** SIDE BAR *******************************************************

st.sidebar.title("GIT Bot")
st.sidebar.button("New Chat")
st.sidebar.header("My Conversation")
st.sidebar.text(st.session_state.thread_id)
    
for message in st.session_state.message_history:
    with st.chat_message(message['role']):
        st.text(message['content'])

CONFIG = {"configurable" : {'thread_id' : st.session_state.thread_id}}

user_input = st.chat_input("Ask anything...")

if user_input:
    st.session_state.message_history.append({"role" : "user", "content" : user_input})
    with st.chat_message("user"):
        st.text(user_input)
        
    with st.spinner("Thinking..."):
        with st.chat_message("ai"):
            
            response = st.write_stream(
                message_chunks.content for message_chunks, meta_data in app.stream({'messages' : user_input}, config=CONFIG, stream_mode="messages")
            )
            
        st.session_state.message_history.append({"role" : "ai", "content" : response})
            