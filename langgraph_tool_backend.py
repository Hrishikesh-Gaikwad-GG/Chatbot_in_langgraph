from langgraph.graph import StateGraph, END, START
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage, HumanMessage
from langchain_openai import ChatOpenAI
from langgraph.graph.message import add_messages
from langgraph.checkpoint.sqlite import SqliteSaver
from dotenv import load_dotenv
import sqlite3

from langgraph.prebuilt import ToolNode, tools_condition
from langchain_community.tools import DuckDuckGoSearchRun, TavilySearchResults
from langchain_core.tools import tool






class ChatState(TypedDict):

    messages : Annotated[list[BaseMessage], add_messages]



load_dotenv()
llm = ChatOpenAI(model = 'gpt-4o-mini', max_completion_tokens = 1000)


# Tools

search_tool = DuckDuckGoSearchRun()
search_tool2 = TavilySearchResults(k = 5)

@tool
def calculator(first_num: float, second_num: float, operation: str) -> dict:
    """
    Perform a basic arithmetic operation on two numbers.
    Supported operations: add, sub, mul, div
    """

    try:
        if operation == 'add':
            result = first_num + second_num
        elif operation == 'sub':
            result = first_num - second_num

        elif operation == 'mul':
            result = first_num * second_num

        elif operation == 'div':
            if second_num == 0:
                return {'error': 'Division by zero is not allowed'}
            
            result = first_num / second_num

        else:
            return {"error": f"Unsupported operation '{operation}'"}
        
        return {"first_num": first_num, "second_num": second_num, "operation": operation, "result": result}
            

    except Exception as e:
        return {'error': str(e)}
    
tools = [calculator, search_tool2]
llm_with_tools = llm.bind_tools(tools)

def chat_node(state : ChatState):

    # take user query from state
    messages = state['messages']

    # send to llm
    response = llm_with_tools.invoke(messages)

    # response store state
    return {'messages':[response]}

conn = sqlite3.connect(database = 'chatbot.db', check_same_thread=False)

tool_node = ToolNode(tools)

checkpointer = SqliteSaver(conn = conn)

graph = StateGraph(ChatState)
graph.add_node("chat_node", chat_node)
graph.add_node("tools", tool_node)

# edges

graph.add_edge(START, "chat_node")

graph.add_conditional_edges("chat_node", tools_condition)

graph.add_edge('tools', 'chat_node')

chatbot = graph.compile(checkpointer = checkpointer)


def retrieve_all_threads():
    all_threads = set()
    for checkpoint in checkpointer.list(None):
        all_threads.add(checkpoint.config['configurable']['thread_id']) 

    return list(all_threads)


