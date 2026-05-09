"""
LLM provider configuration for the AI Agent Security projects.
Defaults to local Ollama with Llama-3.1 for reproducibility and zero API cost.
"""

import os
from langchain_ollama import ChatOllama, OllamaEmbeddings


DEFAULT_MODEL = os.getenv("LLM_MODEL", "llama3.1")
DEFAULT_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
DEFAULT_EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "nomic-embed-text")


def get_llm(
    model: str = DEFAULT_MODEL,
    temperature: float = 0.0,
    base_url: str = DEFAULT_BASE_URL,
    **kwargs,
) -> ChatOllama:
    return ChatOllama(
        model=model,
        temperature=temperature,
        base_url=base_url,
        **kwargs,
    )


def get_embedding_model(
    model: str = DEFAULT_EMBEDDING_MODEL,
    base_url: str = DEFAULT_BASE_URL,
) -> OllamaEmbeddings:
    return OllamaEmbeddings(model=model, base_url=base_url)


def get_judge_llm(temperature: float = 0.0) -> ChatOllama:
    """Separate LLM instance used as a safety judge / evaluator."""
    return get_llm(temperature=temperature)
