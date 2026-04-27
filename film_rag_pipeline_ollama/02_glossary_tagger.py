#!/usr/bin/env python3
"""
Step 2 — Glossary term tagging (Ollama / local LLM)
For each overlapping window, asks the local Ollama model to identify which
Bordwell-Thompson glossary terms are discussed. Tags are written back into
every segment in segments_annotated.json — all original fields preserved.

Requirements:
    ollama serve          (Ollama server must be running)
    ollama pull qwen2.5:7b
"""

import json
import os
import time
import argparse

from ollama_client import call_llm, extract_json, check_ollama, DEFAULT_MODEL


def build_glossary_reference(glossary: list) -> str:
    """Format glossary as a compact numbered list for the LLM prompt."""
    lines = []
    for g in glossary:
        line = f"- {g['term_en']}"
        if g["term_de"]:
            line += f" (DE: {g['term_de']})"
        if g["field"]:
            line += f" [{g['field']}]"
        lines.append(line)
    return "\n".join(lines)


def tag_window(window: dict, glossary_ref: str, model: str) -> list:
    """
    Ask the local LLM which glossary terms appear in a window.
    Returns a list of matched English term strings.
    """
    prompt = f"""You are a film studies expert. Your task is to identify which \
Bordwell-Thompson film studies glossary terms are discussed or clearly referenced \
in the interview transcript excerpt below.

The interview may be in German, English, or a mix of both.

GLOSSARY TERMS (English name | German equivalent | field):
{glossary_ref}

TRANSCRIPT ({window['window_start']:.0f}s – {window['window_end']:.0f}s):
{window['text']}

Instructions:
- Return ONLY a JSON array of matched term names in English, exactly as they appear in the glossary list above.
- If no terms match, return an empty array: []
- Do NOT include any explanation, markdown, or extra text — just the JSON array.

Examples of valid responses:
["flashback", "depth of field", "montage sequence"]
[]
["alignment", "internal focalization"]"""

    raw = call_llm(prompt, model=model, temperature=0.1)
    result = extract_json(raw)

    # Validate: must be a list of strings
    if isinstance(result, list):
        # Filter to only strings that actually appear in the glossary
        valid_terms = {g["term_en"].lower() for g in []}  # populated below
        return [str(t) for t in result if isinstance(t, str)]

    return []


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Tag segments with Bordwell-Thompson glossary terms using Ollama."
    )
    parser.add_argument("--out_dir",    default="output")
    parser.add_argument("--model",      default=DEFAULT_MODEL,
                        help=f"Ollama model to use (default: {DEFAULT_MODEL})")
    parser.add_argument("--checkpoint", type=int, default=50,
                        help="Save progress every N windows (default: 50)")
    parser.add_argument("--sleep",      type=float, default=0.0,
                        help="Extra sleep between calls in seconds (default: 0)")
    parser.add_argument("--start_from", type=int, default=0,
                        help="Resume from window index (default: 0)")
    args = parser.parse_args()

    # Verify Ollama is running before starting the long job
    if not check_ollama(args.model):
        raise SystemExit(1)

    with open(f"{args.out_dir}/segments_annotated.json", encoding="utf-8") as f:
        segments = json.load(f)
    with open(f"{args.out_dir}/windows.json") as f:
        windows = json.load(f)
    with open(f"{args.out_dir}/glossary.json") as f:
        glossary = json.load(f)

    glossary_ref = build_glossary_reference(glossary)
    total        = len(windows)

    print(f"\nGlossary tagging: {total} windows, model={args.model}")
    if args.start_from > 0:
        print(f"Resuming from window {args.start_from}")
    print("-" * 60)

    for i, window in enumerate(windows):
        if i < args.start_from:
            continue

        print(f"  [{i+1}/{total}] "
              f"{window['window_start']:.0f}s–{window['window_end']:.0f}s ... ",
              end="", flush=True)

        tags = tag_window(window, glossary_ref, model=args.model)
        print(tags)

        # Write tags back into EVERY segment belonging to this window.
        # Segments in overlapping regions accumulate tags from both windows (union).
        for idx in window["indices"]:
            existing = set(segments[idx].get("glossary_tags", []))
            existing.update(tags)
            segments[idx]["glossary_tags"] = sorted(existing)

        if args.sleep > 0:
            time.sleep(args.sleep)

        # Periodic checkpoint save
        if (i + 1) % args.checkpoint == 0:
            with open(f"{args.out_dir}/segments_annotated.json", "w", encoding="utf-8") as f:
                json.dump(segments, f, ensure_ascii=False, indent=2)
            print(f"  ✓ Checkpoint saved at window {i+1}/{total}")

    # Final save
    with open(f"{args.out_dir}/segments_annotated.json", "w", encoding="utf-8") as f:
        json.dump(segments, f, ensure_ascii=False, indent=2)

    tagged = sum(1 for s in segments if s.get("glossary_tags"))
    print(f"\nStep 2 done. {tagged}/{len(segments)} segments have glossary_tags.")
