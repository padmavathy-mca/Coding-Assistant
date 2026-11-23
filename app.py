
import json
import streamlit as st
from config import APP_NAME, SUPPORTED_LANGUAGES
from services.code_service import (
    generate_code,
    debug_code,
    explain_code,
    optimize_code,
    execute_python,
)

# LangGraph coding workflow
try:
    from agents.code_graph import run_code_agent
    LANGGRAPH_AVAILABLE = True
    LANGGRAPH_ERROR = ""
except ImportError as error:
    LANGGRAPH_AVAILABLE = False
    LANGGRAPH_ERROR = str(error)

# LangGraph Playwright workflow
try:
    from workflows.browser_graph import run_browser_workflow
    from agents.browser_agent import generate_browser_tests
    BROWSER_AVAILABLE = True
    BROWSER_ERROR = ""
except ImportError as error:
    BROWSER_AVAILABLE = False
    BROWSER_ERROR = str(error)

# PAGE CONFIGURATION
st.set_page_config(
    page_title=APP_NAME,
    page_icon="💻",
    layout="wide"
)

# SESSION STATE
DEFAULTS = {
    "code": "",
    "language": "Python",
    "output": "",
    "ai_response": "",
    "error_message": "",
    "browser_results": None,
    "browser_summary": "",
    "browser_generated_steps": [],
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value

# CUSTOM CSS
st.markdown("""
<style>
.stApp {
    background-color: #0e1117;
    color: #e6edf3;
}
.block-container {
    padding-top: 1.5rem;
}
div[data-testid="stSidebar"] {
    background-color: #161b22;
}
.stButton button {
    border-radius: 8px;
    font-weight: 600;
}
div[data-testid="stTextArea"] textarea {
    background-color: #161b22;
    color: #e6edf3;
    font-family: monospace;
}
</style>
""", unsafe_allow_html=True)

# HELPER FUNCTIONS
def extract_agent_response(result):
    """Extract useful output from the LangGraph state."""
    if isinstance(result, str):
        return result

    if isinstance(result, dict):
        for key in ("code", "response", "output", "review", "plan"):
            value = result.get(key)
            if value:
                return str(value)

        return json.dumps(result, indent=2, default=str)

    return str(result)


def show_ai_response():
    """Display the latest AI response."""
    if st.session_state.ai_response:
        st.markdown("### AI Response")
        st.markdown(st.session_state.ai_response)

        st.download_button(
            "⬇ Download AI Response",
            data=st.session_state.ai_response,
            file_name="devpilot_ai_response.md",
            mime="text/markdown"
        )


def run_coding_agent(language, prompt):
    """Invoke the LangGraph coding workflow."""
    if not LANGGRAPH_AVAILABLE:
        st.error(
            "LangGraph workflow is unavailable. "
            "Check agents/code_graph.py and its imports."
        )
        st.code(LANGGRAPH_ERROR)
        return

    try:
        with st.spinner("DevPilot agents are working..."):
            result = run_code_agent(
                user_request=prompt,
                language=language
            )

        st.session_state.ai_response = extract_agent_response(result)
        st.success("LangGraph workflow completed.")

    except Exception as error:
        st.error(f"LangGraph execution failed: {error}")


# SIDEBAR
with st.sidebar:
    st.markdown("""
    <div style="padding: 12px 0 18px 0;">
        <div style="font-size: 34px; font-weight: 800; color: #00bcd4;">
            ⚡ DevPilot
        </div>
        <div style="font-size: 12px; color: #999;">
            AI CODING ASSISTANT
        </div>
        <div style="font-size: 11px; color: #666; margin-top: 5px;">
            Generate · Debug · Analyze · Test
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown("### Workspace")

    selected_page = st.radio(
        "Navigation",
        [
            "Code Workspace",
            "AI Code Generator",
            "Debug Assistant",
            "Code Explainer",
            "Code Optimizer",
            "Playwright Browser Testing",
        ],
        label_visibility="collapsed"
    )

    st.divider()
    st.markdown("### Programming Language")

    if st.session_state.language not in SUPPORTED_LANGUAGES:
        st.session_state.language = SUPPORTED_LANGUAGES[0]

    st.session_state.language = st.selectbox(
        "Select language",
        SUPPORTED_LANGUAGES,
        index=SUPPORTED_LANGUAGES.index(
            st.session_state.language
        )
    )

    st.divider()
    st.markdown("### System Status")
    st.caption("LLM: Ollama / Qwen2.5-coder")
    st.caption(
        "LangGraph: " +
        ("Connected" if LANGGRAPH_AVAILABLE else "Unavailable")
    )
    st.caption(
        "Playwright: " +
        ("Workflow connected" if BROWSER_AVAILABLE else "Unavailable")
    )

    st.divider()
    st.caption("DevPilot AI | Local Development")


# HEADER
st.title("💻 DevPilot AI")
st.caption(
    "Generate, debug, explain, optimize and test code "
    "using AI agents and browser automation."
)
st.markdown(
    f"**Current Language:** `{st.session_state.language}`"
)
st.divider()


# 1. CODE WORKSPACE
def render_workspace():
    st.subheader("📝 Code Workspace")

    left, right = st.columns([1.6, 1])

    with left:
        st.markdown("### Code Editor")

        st.session_state.code = st.text_area(
            "Write or paste your code",
            value=st.session_state.code,
            height=400,
            key="workspace_editor",
            placeholder="Write your code here..."
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            if st.button("▶ Run Code", use_container_width=True):
                if st.session_state.language != "Python":
                    st.warning("Execution currently supports Python only.")

                elif not st.session_state.code.strip():
                    st.warning("Enter code before execution.")

                else:
                    result = execute_python(st.session_state.code)

                    st.session_state.output = (
                        result.get("stdout", "")
                        if result.get("returncode") == 0
                        else result.get("stderr", "")
                    )

                    st.session_state.error_message = result.get(
                        "stderr", ""
                    )

        with col2:
            if st.button("🐛 Debug", use_container_width=True):
                if st.session_state.code.strip():
                    with st.spinner("Analyzing code..."):
                        st.session_state.ai_response = debug_code(
                            st.session_state.language,
                            st.session_state.code,
                            st.session_state.error_message
                        )
                else:
                    st.warning("Enter code before debugging.")

        with col3:
            if st.button("🗑 Clear", use_container_width=True):
                st.session_state.code = ""
                st.session_state.output = ""
                st.session_state.ai_response = ""
                st.session_state.error_message = ""
                st.rerun()

        st.markdown("### 🖥 Console Output")

        if st.session_state.output:
            st.code(st.session_state.output, language="text")
        else:
            st.info("Execution output will appear here.")

    with right:
        st.markdown("### 🤖 AI Assistant")

        user_prompt = st.text_area(
            "Ask DevPilot AI",
            height=120,
            placeholder="Describe the code you want to generate..."
        )

        action = st.selectbox(
            "AI Action",
            [
                "Generate Code (LangGraph)",
                "Debug Code",
                "Explain Code",
                "Optimize Code"
            ]
        )

        if st.button("✨ Ask AI", use_container_width=True):
            if action == "Generate Code (LangGraph)":
                if user_prompt.strip():
                    run_coding_agent(
                        st.session_state.language,
                        user_prompt
                    )
                else:
                    st.warning("Enter your coding requirement.")

            elif action == "Debug Code":
                if st.session_state.code.strip():
                    with st.spinner("Analyzing code..."):
                        st.session_state.ai_response = debug_code(
                            st.session_state.language,
                            st.session_state.code,
                            user_prompt or st.session_state.error_message
                        )
                else:
                    st.warning("Enter code before debugging.")

            elif action == "Explain Code":
                if st.session_state.code.strip():
                    with st.spinner("Explaining code..."):
                        st.session_state.ai_response = explain_code(
                            st.session_state.language,
                            st.session_state.code
                        )
                else:
                    st.warning("Enter code before explaining.")

            elif action == "Optimize Code":
                if st.session_state.code.strip():
                    with st.spinner("Optimizing code..."):
                        st.session_state.ai_response = optimize_code(
                            st.session_state.language,
                            st.session_state.code
                        )
                else:
                    st.warning("Enter code before optimizing.")

        show_ai_response()


# 2. AI CODE GENERATOR
def render_generator():
    st.subheader("✨ AI Code Generator")

    st.caption(
        "Generate code using your LangGraph coding workflow "
        "and local Llama model."
    )

    prompt = st.text_area(
        "Describe what you want to build",
        height=180,
        placeholder=(
            "Example: Create a Python program to manage "
            "student records using OOP."
        )
    )

    if st.button("🚀 Generate with AI Agents", type="primary"):
        if prompt.strip():
            run_coding_agent(
                st.session_state.language,
                prompt
            )
        else:
            st.warning("Enter your coding requirement.")

    show_ai_response()

    if st.session_state.ai_response:
        if st.button("Use Generated Response in Editor"):
            st.session_state.code = st.session_state.ai_response
            st.rerun()


# 3. DEBUG ASSISTANT
def render_debugger():
    st.subheader("🐛 AI Debugging Studio")

    code = st.text_area(
        "Paste your code",
        value=st.session_state.code,
        height=300,
        key="debug_editor"
    )

    error = st.text_area(
        "Error message / traceback",
        placeholder="Paste your error message here..."
    )

    if st.button("Analyze and Fix", type="primary"):
        if code.strip():
            with st.spinner("AI is analyzing the error..."):
                st.session_state.ai_response = debug_code(
                    st.session_state.language,
                    code,
                    error
                )
        else:
            st.warning("Paste code before debugging.")

    show_ai_response()


# 4. CODE EXPLAINER
def render_explainer():
    st.subheader("🔍 Code Explainer")

    code = st.text_area(
        "Paste code to understand",
        value=st.session_state.code,
        height=300,
        key="explain_editor"
    )

    if st.button("Explain Code", type="primary"):
        if code.strip():
            with st.spinner("Explaining code..."):
                st.session_state.ai_response = explain_code(
                    st.session_state.language,
                    code
                )
        else:
            st.warning("Paste code to explain.")

    show_ai_response()


# 5. CODE OPTIMIZER
def render_optimizer():
    st.subheader("⚡ Code Optimizer")

    code = st.text_area(
        "Paste code to optimize",
        value=st.session_state.code,
        height=300,
        key="optimize_editor"
    )

    if st.button("Optimize Code", type="primary"):
        if code.strip():
            with st.spinner("Optimizing code..."):
                st.session_state.ai_response = optimize_code(
                    st.session_state.language,
                    code
                )
        else:
            st.warning("Paste code to optimize.")

    show_ai_response()


# 6. PLAYWRIGHT BROWSER TESTING
def render_browser_testing():
    from pathlib import Path
    from urllib.parse import urlparse
    import ipaddress
    import socket

    st.subheader("🌐 Playwright Browser Testing")
    st.caption(
        "Generate browser test steps with Llama, execute them using "
        "Playwright, and review the test report."
    )

    if not BROWSER_AVAILABLE:
        st.error("Browser workflow or test generator is unavailable.")
        st.code(BROWSER_ERROR)
        st.info(
            "Check workflows/browser_graph.py, agents/browser_agent.py, "
            "services/browser_service.py and their dependencies."
        )
        return

    st.warning(
        "Only test websites you own or are authorized to test. "
        "This interface blocks localhost and private/reserved IP destinations."
    )

    url = st.text_input(
        "Website URL",
        placeholder="https://example.com",
        key="browser_target_url"
    )

    st.markdown("### 🤖 AI Test Generation")

    test_description = st.text_area(
        "What would you like to test?",
        placeholder=(
            "Example: Verify the homepage displays Example Domain "
            "and capture a screenshot."
        ),
        height=100,
        key="browser_test_description"
    )

    # Generate test cases using Llama
    if st.button("✨ Generate Test Cases", use_container_width=True):
        if not url.strip():
            st.warning("Enter the website URL first.")

        elif not test_description.strip():
            st.warning("Describe what you want to test.")

        else:
            try:
                with st.spinner("Llama is generating browser test cases..."):
                    generated_steps = generate_browser_tests(
                        url=url.strip(),
                        website_description=test_description.strip()
                    )

                if not isinstance(generated_steps, list) or not generated_steps:
                    raise ValueError(
                        "The AI did not return a valid test-step list."
                    )

                st.session_state.browser_generated_steps = generated_steps
                st.session_state["browser_steps_editor"] = json.dumps(
                    generated_steps,
                    indent=4
                )

                st.success(
                    f"Generated {len(generated_steps)} browser test steps."
                )

            except Exception as error:
                st.error(f"Test generation failed: {error}")

    # Default test steps
    default_steps = [
        {"action": "assert_text", "text": "Example Domain"},
        {"action": "screenshot"}
    ]

    current_steps = (
        st.session_state.get("browser_generated_steps")
        or default_steps
    )

    st.markdown("### 🧪 Review Browser Test Steps")

    steps_json = st.text_area(
        "Generated test cases (JSON) — you can edit these before running",
        value=json.dumps(current_steps, indent=4),
        height=260,
        key="browser_steps_editor"
    )

    with st.expander("Supported browser actions"):
        st.code(
            """[
  {"action": "navigate"},
  {"action": "assert_text", "text": "Welcome"},
  {"action": "fill", "selector": "#username", "value": "Developer"},
  {"action": "click", "selector": "button"},
  {"action": "screenshot"}
]""",
            language="json"
        )

    # Execute tests using LangGraph + Playwright
    if st.button(
        "▶ Run Browser Tests",
        type="primary",
        use_container_width=True
    ):
        try:
            if not url.strip():
                raise ValueError("Enter a website URL.")

            parsed = urlparse(url.strip())

            if parsed.scheme not in ("http", "https"):
                raise ValueError("Only HTTP and HTTPS URLs are supported.")

            if not parsed.hostname or parsed.username or parsed.password:
                raise ValueError(
                    "Enter a valid URL without embedded credentials."
                )

            if parsed.hostname.lower() == "localhost":
                raise ValueError(
                    "Localhost is blocked by this safety check. "
                    "Use a public test website for this run."
                )

            # Basic DNS/IP screening.
            # Enforce this again in the browser/network execution layer
            # before deploying the application.
            try:
                resolved = socket.getaddrinfo(
                    parsed.hostname,
                    parsed.port or (
                        443 if parsed.scheme == "https" else 80
                    ),
                    type=socket.SOCK_STREAM
                )
            except socket.gaierror as error:
                raise ValueError(
                    f"Could not resolve website hostname: {error}"
                )

            for entry in resolved:
                address = ipaddress.ip_address(entry[4][0])

                if not address.is_global:
                    raise ValueError(
                        "Private, loopback, link-local or reserved network "
                        "destinations are blocked."
                    )

            # Validate generated JSON
            steps = json.loads(steps_json)

            if not isinstance(steps, list) or not steps:
                raise ValueError(
                    "Test steps must be a non-empty JSON list."
                )

            allowed_actions = {
                "navigate",
                "click",
                "fill",
                "assert_text",
                "screenshot"
            }

            for index, step in enumerate(steps, start=1):
                if not isinstance(step, dict):
                    raise ValueError(
                        f"Test step {index} must be a JSON object."
                    )

                action = step.get("action")

                if action not in allowed_actions:
                    raise ValueError(
                        f"Unsupported browser action in step {index}: {action}"
                    )

                if action == "assert_text":
                    if not str(step.get("text", "")).strip():
                        raise ValueError(
                            f"Step {index}: assert_text requires non-empty text."
                        )

                if action == "click":
                    if not str(step.get("selector", "")).strip():
                        raise ValueError(
                            f"Step {index}: click requires a selector."
                        )

                if action == "fill":
                    if not str(step.get("selector", "")).strip():
                        raise ValueError(
                            f"Step {index}: fill requires a selector."
                        )

                    if not isinstance(step.get("value"), str):
                        raise ValueError(
                            f"Step {index}: fill requires a string value."
                        )

                # browser_service currently expects step["url"] for navigate.
                # Use the entered URL when the AI does not provide one.
                if action == "navigate":
                    target = step.get("url", url.strip())
                    target_parsed = urlparse(target)

                    if (
                        target_parsed.scheme != parsed.scheme
                        or target_parsed.hostname != parsed.hostname
                        or target_parsed.port != parsed.port
                    ):
                        raise ValueError(
                            "Navigation to a different website origin is blocked."
                        )

                    step["url"] = target

            # Run browser workflow
            with st.spinner(
                "LangGraph is running Playwright browser tests..."
            ):
                result = run_browser_workflow(
                    url=url.strip(),
                    steps=steps
                )

            if not isinstance(result, dict):
                raise ValueError(
                    "The browser workflow returned an unexpected response."
                )

            st.session_state.browser_results = result
            st.session_state.browser_summary = result.get(
                "summary",
                "Browser workflow completed."
            )

            st.success("Browser test execution finished.")

        except json.JSONDecodeError as error:
            st.error(f"Invalid JSON in test steps: {error}")

        except ValueError as error:
            st.error(str(error))

        except Exception as error:
            st.error(f"Browser testing failed: {error}")

    # DISPLAY BROWSER TEST REPORT
    results = st.session_state.get("browser_results")

    if results:
        st.divider()
        st.markdown("### 📊 Browser Test Report")

        st.write(
            st.session_state.get("browser_summary", "")
        )

        test_results = results.get("results", [])

        if not isinstance(test_results, list):
            test_results = []

        passed = sum(
            1 for item in test_results
            if isinstance(item, dict)
            and str(item.get("status", "")).upper() == "PASS"
        )

        failed = sum(
            1 for item in test_results
            if isinstance(item, dict)
            and str(item.get("status", "")).upper() == "FAIL"
        )

        metric1, metric2, metric3 = st.columns(3)

        metric1.metric("Total Steps", len(test_results))
        metric2.metric("Passed", passed)
        metric3.metric("Failed", failed)

        for index, item in enumerate(test_results, start=1):
            if not isinstance(item, dict):
                continue

            status = str(
                item.get("status", "UNKNOWN")
            ).upper()

            title = (
                f"Step {index} · "
                f"{item.get('action', 'unknown')} · {status}"
            )

            with st.expander(
                title,
                expanded=(status == "FAIL")
            ):
                st.write(item.get("details", ""))

                screenshot = item.get("screenshot")

                if screenshot:
                    screenshot_path = Path(screenshot)

                    if screenshot_path.is_file():
                        st.image(
                            str(screenshot_path),
                            caption=f"Screenshot from step {index}",
                            use_container_width=True
                        )
                    else:
                        st.caption(
                            f"Screenshot path: {screenshot}"
                        )

                if status == "FAIL":
                    st.error(
                        item.get("details", "Test step failed.")
                    )

        workflow_errors = results.get("errors", [])

        if workflow_errors:
            st.markdown("#### Workflow errors")

            for error in workflow_errors:
                st.error(str(error))

        console_errors = results.get("console_errors", [])

        if console_errors:
            with st.expander(
                f"Browser console errors ({len(console_errors)})"
            ):
                for error in console_errors:
                    st.code(str(error))

        failed_requests = results.get("failed_requests", [])

        if failed_requests:
            with st.expander(
                f"Failed network requests ({len(failed_requests)})"
            ):
                for request in failed_requests:
                    st.write(str(request))

        with st.expander("Complete workflow response"):
            st.json(results)


# PAGE ROUTING
if selected_page == "Code Workspace":
    render_workspace()

elif selected_page == "AI Code Generator":
    render_generator()

elif selected_page == "Debug Assistant":
    render_debugger()

elif selected_page == "Code Explainer":
    render_explainer()

elif selected_page == "Code Optimizer":
    render_optimizer()

elif selected_page == "Playwright Browser Testing":
    render_browser_testing()
