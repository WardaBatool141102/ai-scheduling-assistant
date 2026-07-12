import os
import sqlite3
from datetime import datetime
from typing import Annotated, Literal
from typing_extensions import TypedDict

from langchain_core.messages import BaseMessage, SystemMessage
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.sqlite import SqliteSaver

# Import the tools we created in the previous step
from tools import check_availability, reserve_slot, send_booking_notification

# Ensure GROQ API key is available (it will be passed from Flask later)
# Added temperature=0 to make the model responses strict and prevent hallucinated tags
llm = ChatGroq(model_name="llama-3.1-8b-instant", temperature=0)

# Define the state of our graph
class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

# ==========================================
# 1. Nodes (Agents)
# ==========================================

def triage_node(state: AgentState):
    """
    Analyzes the user's input. If it is a booking request, 
    it returns a specific TRANSFER keyword to route the flow.
    """
    system_prompt = SystemMessage(content=(
        "You are the Triage Agent for a scheduling system. Analyze the user's request. "
        "If the user wants to book, reschedule, or check appointment availability, "
        "reply EXACTLY and ONLY with the word 'TRANSFER'. "
        "Otherwise, answer their general questions politely and concisely."
    ))
    
    response = llm.invoke([system_prompt] + state["messages"])
    return {"messages": [response]}

def booking_specialist_node(state: AgentState):
    """
    Handles the appointment booking process. Binds tools to the LLM.
    Includes current date context to resolve relative dates.
    """
    current_date = datetime.now().strftime("%Y-%m-%d")
    
    system_prompt = SystemMessage(content=(
        "You are the Booking Specialist. Your primary job is to help users schedule appointments. "
        f"Today's date is {current_date}. If a user specifies relative dates (like 'tomorrow' or 'next Monday'), "
        "always calculate the exact YYYY-MM-DD date based on today's date before executing any tools. "
        "Workflow: "
        "1. Check availability using the check_availability tool. "
        "2. If the slot is taken, politely negotiate an alternative available time with the user. "
        "3. CRITICAL RULE: You MUST explicitly ask the user for their email address. NEVER call the reserve_slot tool until the user has provided a valid email address in the current conversation. "
        "4. Reserve the slot using the reserve_slot tool. "
        "5. Once reserved, send a confirmation using the send_booking_notification tool. "
        "CRITICAL RULES FOR OUTPUT: "
        "1. You MUST use native tool calling. NEVER output raw XML, <function> tags, or code snippets in your text response. "
        "2. Always act as a conversational assistant and output only readable text."
    ))
    
    tools_list = [check_availability, reserve_slot, send_booking_notification]
    booking_llm = llm.bind_tools(tools_list)
    
    # Filter out the internal 'TRANSFER' message from the history so it doesn't confuse this agent
    filtered_messages = [msg for msg in state["messages"] if msg.content != "TRANSFER"]
    
    response = booking_llm.invoke([system_prompt] + filtered_messages)
    return {"messages": [response]}

# ==========================================
# 2. Routing Logic (Edges)
# ==========================================

def route_triage(state: AgentState) -> Literal["booking_specialist", "END"]:
    """Routes to the booking specialist if the triage agent says 'TRANSFER'."""
    last_message = state["messages"][-1]
    if "TRANSFER" in last_message.content:
        return "booking_specialist"
    return "END"

def route_booking(state: AgentState) -> Literal["tools", "END"]:
    """Routes to tools if the LLM decides to call one, otherwise ends the turn."""
    last_message = state["messages"][-1]
    if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
        return "tools"
    return "END"

# ==========================================
# 3. Build and Compile the Graph
# ==========================================

builder = StateGraph(AgentState)

# Add nodes
builder.add_node("triage", triage_node)
builder.add_node("booking_specialist", booking_specialist_node)
builder.add_node("tools", ToolNode([check_availability, reserve_slot, send_booking_notification]))

# Define the flow
builder.add_edge(START, "triage")
builder.add_conditional_edges("triage", route_triage, {"booking_specialist": "booking_specialist", "END": END})
builder.add_conditional_edges("booking_specialist", route_booking, {"tools": "tools", "END": END})
builder.add_edge("tools", "booking_specialist") # Return to specialist after tool execution

# Setup persistence (Memory DB)
memory_conn = sqlite3.connect("chat_memory.sqlite", check_same_thread=False)
memory_saver = SqliteSaver(memory_conn)

# Compile graph
graph = builder.compile(checkpointer=memory_saver)