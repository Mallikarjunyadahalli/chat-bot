from dotenv import load_dotenv
load_dotenv()

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from typing import TypedDict, Annotated
from langgraph.checkpoint.memory import MemorySaver

llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0.3)

class ChatbotState(TypedDict):
    messages: Annotated[list, add_messages]

def chatbot(state: ChatbotState):
    message = state['messages']
    res = llm.invoke(message)

    return {'messages' : res.content}

graph = StateGraph(ChatbotState)

graph.add_node("chat_bot", chatbot)

graph.add_edge(START, "chat_bot")
graph.add_edge("chat_bot", END)

check_poiter = MemorySaver()

app = graph.compile(checkpointer= check_poiter)

thread_id = '1'

while True:
    question = input("You: ")
    print("\n\n")
    
    if question == "q":
        break
    
    config = {'configurable' : {'thread_id' : thread_id}}

    initial_state = {
        "messages" : (HumanMessage(content=question))
    }

    res = app.invoke(initial_state, config=config)
    print("AI: ", res['messages'][-1].content)
    print("\n\n")
    
print(app.get_state(config=config))