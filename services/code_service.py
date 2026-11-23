
import subprocess
import sys
import tempfile
from pathlib import Path

from services.llm_service import ask_ai

def generate_code(language: str, prompt: str) -> str:
    """Generate code based on the user's requirement."""

    ai_prompt = f"""
You are DevPilot AI, an expert programming assistant.

Task: Generate {language} code for the following requirement:

{prompt}

Instructions:
1. Provide complete working code.
2. Follow programming best practices.
3. Include useful comments.
4. Avoid unnecessary explanations.
5. Return the code in a Markdown code block.
"""

    return ask_ai(ai_prompt)



def debug_code(language: str, code: str, error: str = "") -> str:
    """Analyze code and suggest corrections."""

    ai_prompt = f"""
You are DevPilot AI, an expert debugging assistant.

Programming Language: {language}

Code:
```{language}
{code}
```

Error Message:
{error if error else "No specific error message provided."}

Analyze the code and provide:

1. Identified errors or potential issues.
2. Explanation of why they occur.
3. Corrected code.
4. Explanation of the corrections.

Do not claim that the corrected code has been executed or verified.
"""

    return ask_ai(ai_prompt)



def explain_code(language: str, code: str) -> str:
    """Explain the given code in beginner-friendly language."""

    ai_prompt = f"""
You are DevPilot AI, an expert programming instructor.

Programming Language: {language}

Explain this code:

```{language}
{code}
```

Include:

1. Purpose of the code.
2. Step-by-step explanation.
3. Important functions and variables.
4. Programming concepts used.
5. Expected output, if applicable.

Use simple and clear language.
"""

    return ask_ai(ai_prompt)

def optimize_code(language: str, code: str) -> str:
    """Suggest an optimized version of the code."""

    ai_prompt = f"""
You are DevPilot AI, an expert code optimization assistant.

Programming Language: {language}

Original Code:
```{language}
{code}
```

Optimize this code.

Consider:
1. Readability.
2. Performance.
3. Time and space complexity where relevant.
4. Code quality and maintainability.
5. Best programming practices.

Return:
- Optimized code.
- Explanation of improvements.
- Complexity analysis where applicable.

Do not claim that the optimized code has been benchmarked.
"""

    return ask_ai(ai_prompt)


def execute_python(code: str) -> dict:
    """
    Execute Python code in a temporary file.

    Note: This is a local development executor,
    NOT a secure sandbox for untrusted code.
    """

    if not code or not code.strip():
        return {
            "stdout": "",
            "stderr": "No Python code provided.",
            "returncode": 1
        }

    temp_file = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".py",
            encoding="utf-8",
            delete=False
        ) as file:

            file.write(code)
            temp_file = Path(file.name)

        result = subprocess.run(
            [sys.executable, str(temp_file)],
            capture_output=True,
            text=True,
            timeout=10,
            cwd=tempfile.gettempdir()
        )

        return {
            "stdout": result.stdout,
            "stderr": result.stderr,
            "returncode": result.returncode
        }

    except subprocess.TimeoutExpired:
        return {
            "stdout": "",
            "stderr": "Execution timed out after 10 seconds.",
            "returncode": 1
        }

    except Exception as error:
        return {
            "stdout": "",
            "stderr": str(error),
            "returncode": 1
        }

    finally:
        if temp_file and temp_file.exists():
            try:
                temp_file.unlink()
            except OSError:
                pass
