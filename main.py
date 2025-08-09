from langgraph.graph import StateGraph,START,END
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage, HumanMessage
from langchain_openai import ChatOpenAI
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver

from dotenv import load_dotenv
import os

from setuptools.logging import configure


class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage],add_messages]

load_dotenv()

llm=ChatOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
def chat_node(state: ChatState):
    #take user query from state
     messages= state['messages']
     # send to llm
     response = llm.invoke(messages)
     #response store state
     return {'messages':[response]}

checkpointer=MemorySaver()
graph=StateGraph(ChatState)
graph.add_node('chat_node',chat_node)
graph.add_edge(START,'chat_node')
graph.add_edge('chat_node',END)
Chatbot=graph.compile(checkpointer=checkpointer)

thread_id='1'


while True:
    user_message=input('User:')
    if user_message.strip().lower() in ['exit','quit','bye','thank you']:
        break
    config={'configurable':{'thread_id':thread_id}}

    response=Chatbot.invoke({'messages':[HumanMessage(content=user_message)]},config=config)
    print('AI:', response['messages'][-1].content)