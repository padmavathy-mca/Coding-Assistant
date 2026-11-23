
import json
from services.llm_service import ask_ai


ALLOWED_ACTIONS = {
    "navigate",
    "click",
    "fill",
    "assert_text",
    "screenshot",
}


def generate_browser_tests(url: str, website_description: str = ""):
    """Generate structured browser test steps using Llama."""

    prompt = f"""
You are a browser testing assistant.

Website URL: {url}
Website description: {website_description or "Not provided"}

Generate up to 5 simple browser test steps.

Allowed actions:
1. assert_text: requires text
2. screenshot: requires no additional fields
3. click: requires selector
4. fill: requires selector and value
5. navigate: requires no additional fields; navigates to the supplied website URL.

Rules:
- Return exactly one JSON array.
- Return valid JSON only.
- Do not use Markdown or explanations.
- Do not invent URLs or navigate to other websites.
- Do not generate more than 5 steps.
- Use only the allowed actions.

Example:
[
{{"action": "assert_text", "text": "Example Domain"}},
{{"action": "screenshot"}}
]
"""

    response = ask_ai(prompt)

    if not isinstance(response, str) or response.startswith("LLM Error:"):
        raise RuntimeError(f"LLM generation failed: {response}")

    decoder = json.JSONDecoder()
    tests = None

    # Extract the first valid JSON array.
    for index, char in enumerate(response):
        if char == "[":
            try:
                parsed, _ = decoder.raw_decode(response[index:])

                if isinstance(parsed, list):
                    tests = parsed
                    break
            except json.JSONDecodeError:
                continue

    if not isinstance(tests, list) or not tests:
        raise ValueError(
            f"No valid test array returned. Model response: {response[:500]}"
        )

    if len(tests) > 5:
        raise ValueError("Llama generated more than 5 test steps.")

    validated_tests = []

    for step in tests:
        if not isinstance(step, dict):
            raise ValueError("Each test step must be a JSON object.")

        action = step.get("action")

        if action not in ALLOWED_ACTIONS:
            raise ValueError(f"Unsupported browser action: {action}")

        if action == "assert_text" and not isinstance(step.get("text"), str):
            raise ValueError("assert_text requires a text field.")

        if action == "navigate":
            if "url" in step and not isinstance(step["url"], str):
                raise ValueError("navigate requires a valid URL.")
        
        if action == "click" and not isinstance(step.get("selector"), str):
            raise ValueError("click requires a selector field.")

        if action == "fill":
            if not isinstance(step.get("selector"), str):
                raise ValueError("fill requires a selector field.")
            if not isinstance(step.get("value"), str):
                raise ValueError("fill requires a value field.")

        validated_tests.append(step)

    return validated_tests
