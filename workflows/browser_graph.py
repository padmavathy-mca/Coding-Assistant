
from typing import TypedDict, List, Dict, Any

from langgraph.graph import StateGraph, END
from services.browser_service import run_browser_test


# ==================================================
# BROWSER WORKFLOW STATE
# ==================================================

class BrowserState(TypedDict, total=False):
    url: str
    steps: List[Dict[str, Any]]
    results: List[Dict[str, Any]]
    console_errors: List[str]
    failed_requests: List[str]
    errors: List[str]
    summary: str


# ==================================================
# EXECUTION NODE
# ==================================================

def execute_browser_node(state: BrowserState):

    try:
        result = run_browser_test(
            url=state["url"],
            steps=state.get("steps", [])
        )

        return {
            "results": result.get("results", []),
            "console_errors": result.get("console_errors", []),
            "failed_requests": result.get("failed_requests", []),
            "errors": result.get("errors", [])
        }

    except Exception as error:

        return {
            "results": [],
            "console_errors": [],
            "failed_requests": [],
            "errors": [str(error)]
        }


# ==================================================
# REPORT NODE
# ==================================================

def report_browser_node(state: BrowserState):

    results = state.get("results", [])
    errors = state.get("errors", [])

    passed = sum(
        1 for item in results
        if item.get("status") == "PASS"
    )

    failed = sum(
        1 for item in results
        if item.get("status") == "FAIL"
    )

    console_count = len(state.get("console_errors", []))
    network_count = len(state.get("failed_requests", []))

    summary = (
        f"Browser testing completed. "
        f"Passed: {passed}, Failed: {failed}. "
        f"Console errors: {console_count}, "
        f"Failed network requests: {network_count}."
    )

    if errors:
        summary += f" Workflow errors: {len(errors)}."

    return {
        "summary": summary
    }


# ==================================================
# BUILD LANGGRAPH
# ==================================================

builder = StateGraph(BrowserState)

builder.add_node("execute_browser", execute_browser_node)
builder.add_node("report_browser", report_browser_node)

builder.set_entry_point("execute_browser")

builder.add_edge("execute_browser", "report_browser")
builder.add_edge("report_browser", END)

browser_graph = builder.compile()


# ==================================================
# PUBLIC WORKFLOW FUNCTION
# ==================================================

def run_browser_workflow(url: str, steps: list):

    initial_state = {
        "url": url,
        "steps": steps,
        "results": [],
        "console_errors": [],
        "failed_requests": [],
        "errors": [],
        "summary": ""
    }

    return browser_graph.invoke(initial_state)
