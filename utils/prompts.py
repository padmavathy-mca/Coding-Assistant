
def generate_code_prompt(language, request):
    return f"""
You are an expert software developer.

Generate clean, readable, working code.

Programming language: {language}

User request:
{request}

Requirements:
- Return complete working code.
- Follow best coding practices.
- Include comments where useful.
- Do not add unnecessary explanations inside code.
- Avoid markdown unless explanation is necessary.
"""


def debug_code_prompt(language, code, error):
    return f"""
You are an expert code debugger.

Programming language: {language}

Code:
{code}

Error:
{error if error else "No error message provided. Inspect the code for bugs."}

Analyze the code carefully.

Return your response using these sections:

1. Root Cause
2. Explanation
3. Corrected Code
4. Prevention

Provide the complete corrected code.
"""


def explain_code_prompt(language, code):
    return f"""
Explain the following {language} code in beginner-friendly language.

Code:
{code}

Include:
1. What the code does
2. How it works step by step
3. Important functions and variables
4. Possible improvements
"""


def optimize_code_prompt(language, code):
    return f"""
Optimize the following {language} code.

Code:
{code}

Focus on:
- Performance
- Readability
- Memory efficiency
- Best practices

Return:
1. Optimization explanation
2. Improved complete code
3. Complexity analysis when applicable
"""
