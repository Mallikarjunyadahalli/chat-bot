from langgraph.graph import StateGraph, START ,END
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from langgraph.graph.message import add_messages
from dotenv import load_dotenv
load_dotenv()

from langgraph.prebuilt import tool_node, tools_condition
from langchain_community.tools import tool, DuckDuckGoSearchRun
import requests

llm = ChatGroq(model="openai/gpt-oss-20b")

search_tool = DuckDuckGoSearchRun()

@tool
def calculator(first_num: float, second_num: float, operator: str):
    """ 
        Perform basic operation on two numbers.
        Supported operations: add, sub, mul, div
    """
    
    try:
        if operator == "add":
            result = first_num + second_num 
            
        elif operator == "sub":
            result = first_num - second_num
            
        elif operator == "mul":
            result = first_num * second_num
        elif operator == "div":
            if second_num == 0:
                return {"error" : "Divisible by zero not available."}
            result = first_num / second_num
            
        else:
            return {"error" : f"Unsupported operation {operator}"}
        
        return {"first_num" : first_num, "second_num" : second_num, "operator" : operator, "Result" : result}
    
    except Exception as e:
        return {"error" : f"{str(e)}"}
    
    
tools = [search_tool, calculator]

llm_with_tools = llm.bind_tools(tools=tools)
