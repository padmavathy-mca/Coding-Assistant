
# DevPilot AI

An AI-powered multilingual coding assistant built with Streamlit and Ollama

## Features

- AI code generation
- AI debugging and error analysis
- Code explanation
- Code optimization
- Python code execution
- Multi-language code workspace

## Tech Stack

- Python
- Streamlit
- Ollama
- LangGraph (planned)
- Docker Sandbox (planned)

## Setup

Create virtual environment:

```bash
python -m venv venv
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create `.env`:

```env
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5-coder:1.5b
```

Run:

```bash
streamlit run app.py
```

## Future Improvements

- Monaco Editor
- Multi-agent debugging with LangGraph
- Docker code execution sandbox
- Code diff comparison
- Automated test generation
- Support for more programming languages
- Code history
