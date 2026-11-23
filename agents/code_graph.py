from langgraph.graph import StateGraph, START, END

from agents.agent_state import DevPilotState
from agents.nodes import (
    planner_node,
    code_generator_node,
    code_review_node
)


def review_router(state: DevPilotState):

    if state["is_approved"]:
        return "finish"

    if state["retry_count"] >= state["max_retries"]:
        return "finish"

    return "generate"


builder = StateGraph(DevPilotState)

builder.add_node("planner", planner_node)
builder.add_node("generator", code_generator_node)
builder.add_node("reviewer", code_review_node)

builder.add_edge(START, "planner")
builder.add_edge("planner", "generator")
builder.add_edge("generator", "reviewer")

builder.add_conditional_edges(
    "reviewer",
    review_router,
    {
        "generate": "generator",
        "finish": END
    }
)

code_graph = builder.compile()


def run_code_agent(user_request, language="Python"):

    result = code_graph.invoke({
        "user_request": user_request,
        "language": language,
        "plan": "",
        "code": "",
        "review": "",
        "is_approved": False,
        "retry_count": 0,
        "max_retries": 2
    })

    return result