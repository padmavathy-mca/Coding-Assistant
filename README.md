
# DevPilot AI

An AI-powered multilingual coding assistant built with Streamlit and Gemini.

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
- Google Gemini
- LangGraph (planned)
- Docker Sandbox (planned)

## Setup

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/polycode-ai.git
cd polycode-ai
```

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
GEMINI_API_KEY=your_api_key
GEMINI_MODEL=gemini-2.5-flash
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
- Debug retry loop
- Support for more programming languages
- Code history
