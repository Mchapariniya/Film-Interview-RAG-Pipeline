#!/usr/bin/env python3
"""
Step 6 — Conversational RAG chat (Ollama / local LLM)
Multi-turn conversation grounded in the video transcript index.
Each user message triggers a semantic search; the top-k segments are injected
as context so the local model can cite exact timestamps in its answers.

100% free and local — no API key, no internet required after setup.

Requirements:
    ollama serve
    ollama pull qwen2.5:7b   (or whichever model you chose)

Usage:
    python 06_rag_chat.py
    python 06_rag_chat.py --model qwen2.5:14b --top_k 6
"""

import argparse

from ollama_client import chat, check_ollama, DEFAULT_MODEL
from search import search, init as init_search          # type: ignore

SYSTEM_PROMPT = """You are a film studies research assistant. You have been given \
relevant excerpts from video interviews with filmmakers and film scholars, along \
with their exact timestamps.

Your job:
1. Answer the user's question using the provided transcript excerpts.
2. Always cite timestamps in your answer so the user can jump to that moment \
in the video. Format: [MM:SS] or [HH:MM:SS].
3. If a Bordwell-Thompson film studies term appears in the excerpts, briefly \
explain it in context.
4. If the excerpts do not contain enough information to answer confidently, \
say so clearly — do not speculate.
5. Be concise and scholarly."""


def format_context(hits: list) -> str:
    """Format search results into a readable context block for the LLM."""
    parts = []
    for r in hits:
        tags = ", ".join(r["glossary_tags"]) if r["glossary_tags"] else "none"
        parts.append(
            f"[{r['start_fmt']} – {r['end_fmt']}]  "
            f"speaker={r['speaker']}  "
            f"topic='{r['topic_label']}'  "
            f"film_terms=[{tags}]\n"
            f"{r['text']}"
        )
    return "\n\n---\n\n".join(parts)


def rag_turn(user_query: str, history: list,
             model: str, top_k: int = 5) -> tuple:
    """
    Execute one RAG-augmented conversation turn using Ollama.

    Retrieves relevant segments, injects them as context, and calls
    the local LLM via the /api/chat endpoint.

    Returns:
        (answer_str, updated_history)
    """
    hits    = search(user_query, top_k=top_k)
    context = format_context(hits)

    # The augmented user message contains both the question and the retrieved context
    augmented_content = (
        f"User question: {user_query}\n\n"
        f"Relevant transcript segments from the video database "
        f"(use these to answer, cite the timestamps):\n\n"
        f"{context}"
    )

    history.append({"role": "user", "content": augmented_content})

    answer = chat(
        messages=history,
        model=model,
        system=SYSTEM_PROMPT,
        temperature=0.3,
    )

    history.append({"role": "assistant", "content": answer})
    return answer, history


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Conversational RAG chat over film interview index (Ollama)."
    )
    parser.add_argument("--model",   default=DEFAULT_MODEL,
                        help=f"Ollama model (default: {DEFAULT_MODEL})")
    parser.add_argument("--top_k",   type=int, default=5,
                        help="Number of segments to retrieve per turn (default: 5)")
    parser.add_argument("--db_path", default="./chroma_db")
    args = parser.parse_args()

    # Check Ollama before starting
    if not check_ollama(args.model):
        raise SystemExit(1)

    init_search(db_path=args.db_path)

    print("\nFilm Interview RAG Chat  (Ollama — fully local, no API key)")
    print(f"Model: {args.model}   |   Top-k retrieval: {args.top_k}")
    print("Type your question and press Enter. Type 'quit' to exit.\n")

    history = []
    while True:
        try:
            query = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            break

        if not query:
            continue
        if query.lower() in ("quit", "exit", "q"):
            print("Goodbye.")
            break

        print("Thinking...", flush=True)
        answer, history = rag_turn(query, history,
                                   model=args.model, top_k=args.top_k)
        print(f"\nAssistant:\n{answer}\n")
