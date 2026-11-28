"""LangGraph agent workflow definition for LifeOps AI.

Implements a compiled StateGraph agent orchestrating:
- Intent understanding
- Dynamic tool selection (LangGraph ToolNode)
- RAG document retrieval
- Multi-step tool execution loops
- Final response generation with source citations
"""

import os
from datetime import date
from typing import TypedDict, Annotated, Sequence, List, Dict, Any, Optional
import operator

from langchain_core.messages import BaseMessage, SystemMessage, HumanMessage, AIMessage, ToolMessage
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode

from backend.llm_provider import LLMFactory
from backend.prompts import AGENT_SYSTEM_PROMPT
from tools import ALL_TOOLS


class AgentState(TypedDict):
    """LangGraph state representation."""
    messages: Annotated[Sequence[BaseMessage], operator.add]
    session_id: Optional[str]
    current_date: str
    steps_executed: Annotated[List[Dict[str, Any]], operator.add]


def should_continue(state: AgentState) -> str:
    """Conditional router: checks if the last message contains tool calls."""
    messages = state["messages"]
    last_message = messages[-1]

    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools_node"
    return END


def create_agent_graph(custom_llm=None):
    """Constructs and compiles the LangGraph StateGraph workflow."""
    llm = custom_llm or LLMFactory.get_llm(temperature=0.2)
    llm_with_tools = llm.bind_tools(ALL_TOOLS) if hasattr(llm, "bind_tools") else llm

    tool_node = ToolNode(ALL_TOOLS)

    def agent_node(state: AgentState) -> Dict[str, Any]:
        """Agent reasoning node: invokes LLM with current conversation state."""
        messages = list(state["messages"])
        current_date_str = state.get("current_date", date.today().isoformat())

        # Ensure system prompt is present at the beginning
        if not messages or not isinstance(messages[0], SystemMessage):
            system_msg = SystemMessage(
                content=AGENT_SYSTEM_PROMPT.format(current_date=current_date_str)
            )
            messages = [system_msg] + messages

        response = llm_with_tools.invoke(messages)
        
        step_info = []
        if hasattr(response, "tool_calls") and response.tool_calls:
            for tc in response.tool_calls:
                step_info.append({
                    "type": "tool_call",
                    "name": tc["name"],
                    "args": tc["args"]
                })

        return {
            "messages": [response],
            "steps_executed": step_info
        }

    # Initialize graph
    builder = StateGraph(AgentState)

    builder.add_node("agent_node", agent_node)
    builder.add_node("tools_node", tool_node)

    builder.set_entry_point("agent_node")

    # Add conditional edge from agent to tools or END
    builder.add_conditional_edges(
        "agent_node",
        should_continue,
        {
            "tools_node": "tools_node",
            END: END
        }
    )

    # From tool node, loop back to agent node for multi-step reasoning
    builder.add_edge("tools_node", "agent_node")

    return builder.compile()
