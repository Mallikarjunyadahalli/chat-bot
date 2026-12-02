import streamlit as st 
from backend import app

st.set_page_config(
    page_title="KLS Gogte BOT",
    page_icon="🎓"
)

st.header("🧠 KLS Gogte CHAT-BOT")
st.caption("Ask anything to get accurate answer.")

CONFIG = {"configurable" : {'thread_id' : 'thread-1'}}

if "message_history" not in st.session_state:
    st.session_state.message_history = []
    
for message in st.session_state.message_history:
    role = message['role']
    content = message['content']
    with st.chat_message(message['role']):
        st.text(message['content'])


user_input = st.chat_input("Ask anything...")

if user_input:
    st.session_state.message_history.append({"role" : "user", "content" : user_input})
    with st.chat_message("user"):
        st.text(user_input)
        
    with st.spinner("Thinking..."):
        with st.chat_message("ai"):
            response = app.invoke({"messages" : user_input}, config=CONFIG)
            ai_message = response['messages'][-1].content
            st.session_state.message_history.append({"role" : "ai", "content" : ai_message})
            st.text(ai_message)
            