"""
tools.py

This module provides the core toolset for the Research Assistant Agent,
including LLM interaction, basic document retrieval, and text processing.
"""

import os
import re
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from agent.prompts import ANSWER_SYSTEM_PROMPT, SUMMARY_SYSTEM_PROMPT

# --- Configuration ---
load_dotenv()

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1")
OLLAMA_API_KEY = os.getenv("OLLAMA_API_KEY", "ollama")

# Initialize the OpenAI client for Ollama interaction
client = OpenAI(
    base_url=OLLAMA_BASE_URL,
    api_key=OLLAMA_API_KEY
)

def llm_chat(system_prompt: str, user_prompt: str, temperature: float = 0.2) -> str:
    """
    Sends a prompt to the configured Ollama model and returns the response.
    """
    response = client.chat.completions.create(
        model=OLLAMA_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=temperature
    )

    return response.choices[0].message.content.strip()

def _tokenize(text: str) -> set[str]:
    """
    Converts a string into a set of unique keywords, excluding common stopwords.
    """
    words = re.findall(r"[a-zA-Z0-9]+", text.lower())

    stopwords = {
        "the", "a", "an", "and", "or", "to", "of", "in", "on", "for",
        "is", "are", "was", "were", "what", "when", "where", "how",
        "why", "who", "which", "please", "tell", "me", "about",
        "from", "my", "our", "this", "that", "it", "be", "do",
        "does", "with", "as", "at", "by"
    }

    return {word for word in words if word not in stopwords}

def search_local_docs(question: str, docs_dir: str = "docs", max_results: int = 3) -> str:
    """
    Searches local markdown files based on keyword matching and returns ranked results.
    """
    docs_path = Path(docs_dir)

    if not docs_path.exists():
        return "No docs folder found."

    query_tokens = _tokenize(question)
    scored_docs = []

    # Iterate through all .md files in the directory
    for file_path in docs_path.glob("*.md"):
        text = file_path.read_text(encoding="utf-8")
        lower_text = text.lower()
        score = 0

        for token in query_tokens:
            if token in lower_text:
                score += 1

        if score > 0:
            scored_docs.append((score, file_path.name, text[:1200]))

    if not scored_docs:
        return "No matching document found."

    # Sort by relevance score (descending)
    scored_docs.sort(reverse=True, key=lambda x: x[0])

    results = []
    for score, name, text in scored_docs[:max_results]:
        results.append(
            f"FILE: {name}\n"
            f"MATCH SCORE: {score}\n\n"
            f"CONTENT:\n{text}"
        )

    return "\n\n".join(results)

def summarize(text: str) -> str:
    """
    Summarizes a given text block using the configured LLM.
    """
    prompt = f"Summarize this:\n\n{text}"
    return llm_chat(SUMMARY_SYSTEM_PROMPT, prompt)

def answer_directly(question: str, context: str | None = None, history: str | None = None) -> str:
    """
    Generates a final answer based on the user's question, optional context, and history.
    """
    prompt_parts = []

    if history:
        prompt_parts.append(f"Conversation History:\n\n{history}")

    prompt_parts.append(f"Question:\n\n{question}")

    if context:
        prompt_parts.append(f"Document Context:\n\n{context}")

    prompt_parts.append("Write the final answer.")

    final_prompt = "\n".join(prompt_parts)
    return llm_chat(ANSWER_SYSTEM_PROMPT, final_prompt)