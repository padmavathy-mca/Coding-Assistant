from services.llm_service import llm


def planner_node(state):

    prompt = f"""
You are a senior software development planner.

User requirement:
{state['user_request']}

Programming language:
{state['language']}

Create a concise implementation plan.

Include:
1. Logic
2. Required functions
3. Edge cases
4. Validation
"""

    response = llm.invoke(prompt)

    return {
        "plan": response.content
    }


def code_generator_node(state):

    prompt = f"""
You are an expert programmer.

Requirement:
{state['user_request']}

Language:
{state['language']}

Plan:
{state['plan']}

Review feedback from previous attempt:
{state['review']}

Generate complete working code.

Return code only.
"""

    response = llm.invoke(prompt)

    return {
        "code": response.content,
        "retry_count": state["retry_count"] + 1
    }


def code_review_node(state):

    prompt = f"""
You are a senior code reviewer.

Requirement:
{state['user_request']}

Language:
{state['language']}

Code:
{state['code']}

Review this code for:
- Syntax issues
- Logic errors
- Missing edge cases
- Incorrect assumptions
- Code quality

Return your review in this format:

STATUS: PASS or FAIL

ISSUES:
List issues or say None.

FEEDBACK:
Explain required corrections.
"""

    response = llm.invoke(prompt)

    review_text = response.content

    is_approved = "STATUS: PASS" in review_text.upper()

    return {
        "review": review_text,
        "is_approved": is_approved
    }