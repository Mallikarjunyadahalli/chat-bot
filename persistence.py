from typing import TypedDict
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import StateGraph, START, END
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langgraph.checkpoint.memory import InMemorySaver

load_dotenv()
llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0.6)

class JokeState(TypedDict):
    topic: str
    joke: str
    explanation: str
    
def generate_joke(state: JokeState):
    topic = state['topic']
    prompt = f"""You are a expert joke write, Write one best joke on given topic.
    
            Topic: {topic}
    """
    
    response = llm.invoke(prompt).content
    
    return {'joke' : response}


def generate_joke_explanation(state: JokeState):
    joke = state['joke']
    prompt = f"""You are a expert joke explanaer, Write one best joke explnation on given Joke.
    
            Joke: {joke}
    """
    
    response = llm.invoke(prompt).content
    
    return {'explanation' : response}

graph = StateGraph(JokeState)

check_pointer = InMemorySaver()

graph.add_node("joke", generate_joke)
graph.add_node("explanation", generate_joke_explanation)

graph.add_edge(START, "joke")
graph.add_edge("joke", "explanation")
graph.add_edge("explanation", END)


app = graph.compile(checkpointer=check_pointer)


print("\n============================ THREAD ID 1 ==================================\n")

config = {'configurable' : {'thread_id' : '1'} }

initial_state = {
    'topic' : 'Burger'
}

response = app.invoke(initial_state, config=config)

print("\n\n")
print(response)

print("\n\n")
print(app.get_state(config=config))

print("\n\n")
print(list(app.get_state_history(config=config)))



print("\n============================ THREAD ID 2 ==================================\n")
print("\n")
config2 = {'configurable' : {'thread_id' : '2'} }

response = app.invoke({'topic' : 'pasta'}, config=config2)
print(response)

print("\n\n")
print(app.get_state(config=config))

print("\n\n")
print(list(app.get_state_history(config=config)))