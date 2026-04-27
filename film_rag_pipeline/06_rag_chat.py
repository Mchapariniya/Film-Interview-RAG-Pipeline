#!/usr/bin/env python3
"""
Step 6 — Conversational RAG chat
Multi-turn conversation with Claude, grounded in the video transcript index.
Each user message triggers a semantic search; the top-k segments are injected
as context so Claude can cite exact timestamps in its answers.

Usage:
    python 06_rag_chat.py
    python 06_rag_chat.py --top_k 6 --db_path ./chroma_db
"""

import argparse
from anthropic import Anthropic
from search import search, fmt_time, init as init_search  # type: ignore

client = Anthropic()

SYSTEM_PROMPT = """You are a film studies research assistant with access to a \
database of video interviews with filmmakers and film scholars.

When answering, you will be provided with relevant transcript excerpts and their \
timestamps. Always cite timestamps in your answer so the user can jump directly \
to that moment in the video — format them as [MM:SS] or [HH:MM:SS].

Be specific and scholarly. If a Bordwell-Thompson glossary term appears in the \
retrieved segments, briefly explain it in context. If the retrieved segments do \
not contain enough information to answer confidently, say so clearly rather than \
speculating."""


def format_context(hits: list) -> str:
    """Format search results into an LLM-readable context block."""
    parts = []
    for r in hits:
        tags = ", ".join(r["glossary_tags"]) if r["glossary_tags"] else "—"
        parts.append(
            f"[{r['start_fmt']} – {r['end_fmt']}]  "
            f"speaker={r['speaker']}  topic='{r['topic_label']}'  terms=[{tags}]\n"
            f"{r['text']}"
        )
    return "\n\n---\n\n".join(parts)


def rag_turn(user_query: str, history: list, top_k: int = 5) -> tuple:
    """
    Execute one RAG-augmented conversation turn.

    Returns:
        (answer_str, updated_history)
    """
    hits    = search(user_query, top_k=top_k)
    context = format_context(hits)

    augmented = (
        f"User question: {user_query}\n\n"
        f"Relevant transcript segments retrieved from the video database:\n\n"
        f"{context}\n\n"
        f"Please answer the question, citing the timestamps above where relevant."
    )

    history.append({"role": "user", "content": augmented})

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=900,
        system=SYSTEM_PROMPT,
        messages=history,
    )

    answer = response.content[0].text
    history.append({"role": "assistant", "content": answer})

    return answer, history


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--top_k",   type=int, default=5)
    parser.add_argument("--db_path", default="./chroma_db")
    args = parser.parse_args()

    init_search(db_path=args.db_path)

    print("Film Interview RAG Chat")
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

        answer, history = rag_turn(query, history, top_k=args.top_k)
        print(f"\nAssistant:\n{answer}\n")
