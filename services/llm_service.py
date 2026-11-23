from langchain_ollama import ChatOllama

from config import OLLAMA_MODEL, OLLAMA_BASE_URL


llm = ChatOllama(
    model=OLLAMA_MODEL,
    base_url=OLLAMA_BASE_URL,
    temperature=0,
    num_ctx=2048,
    num_predict=256,
)


def ask_ai(prompt: str) -> str:

    try:
        response = llm.invoke(prompt)

        return response.content

    except Exception as e:

        return f"LLM Error: {str(e)}"