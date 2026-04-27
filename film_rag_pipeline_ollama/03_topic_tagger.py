#!/usr/bin/env python3
"""
Step 3 — Free keyword and topic tagging (Ollama / local LLM)
For each overlapping window, asks the local model to generate:
  - topic_label        : short English phrase describing the window
  - keywords           : open-ended terms (not constrained to the glossary)
  - filmmaking_aspects : high-level category tags

All three fields are written back into every segment in segments_annotated.json.

Requirements:
    ollama serve
    ollama pull qwen2.5:7b
"""

import json
import os
import time
import argparse

from ollama_client import call_llm, extract_json, check_ollama, DEFAULT_MODEL


def tag_topics(window: dict, model: str) -> dict:
    """
    Ask the local LLM for topic/keyword annotation of a window.
    Returns a dict with topic_label, keywords, filmmaking_aspects.
    """
    prompt = f"""You are a film studies researcher analysing interview transcripts.
The interview may be in German, English, or a mix of both.
Return ALL output in English.

TRANSCRIPT ({window['window_start']:.0f}s – {window['window_end']:.0f}s):
{window['text']}

Extract the following from the transcript above:

1. topic_label: A short English phrase (3-6 words) that describes the main topic discussed.
2. keywords: A list of 3-8 specific terms, names, or concepts that are mentioned or strongly implied.
3. filmmaking_aspects: Which of these categories are discussed (include ONLY those actually present):
   acting, directing, cinematography, editing, sound, production, script, theory, biography

Return ONLY valid JSON — no explanation, no markdown — in exactly this format:
{{
  "topic_label": "...",
  "keywords": ["...", "..."],
  "filmmaking_aspects": ["...", "..."]
}}"""

    raw    = call_llm(prompt, model=model, temperature=0.2)
    result = extract_json(raw)

    if isinstance(result, dict):
        return {
            "topic_label":        str(result.get("topic_label", "")).strip(),
            "keywords":           [str(k) for k in result.get("keywords", [])
                                   if isinstance(k, str)],
            "filmmaking_aspects": [str(a) for a in result.get("filmmaking_aspects", [])
                                   if isinstance(a, str)],
        }

    # Fallback if parsing failed completely
    return {"topic_label": "", "keywords": [], "filmmaking_aspects": []}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Tag segments with free keywords and topics using Ollama."
    )
    parser.add_argument("--out_dir",    default="output")
    parser.add_argument("--model",      default=DEFAULT_MODEL,
                        help=f"Ollama model to use (default: {DEFAULT_MODEL})")
    parser.add_argument("--checkpoint", type=int, default=50)
    parser.add_argument("--sleep",      type=float, default=0.0)
    parser.add_argument("--start_from", type=int, default=0,
                        help="Resume from window index")
    args = parser.parse_args()

    if not check_ollama(args.model):
        raise SystemExit(1)

    with open(f"{args.out_dir}/segments_annotated.json", encoding="utf-8") as f:
        segments = json.load(f)
    with open(f"{args.out_dir}/windows.json") as f:
        windows = json.load(f)

    total = len(windows)
    print(f"\nTopic tagging: {total} windows, model={args.model}")
    if args.start_from > 0:
        print(f"Resuming from window {args.start_from}")
    print("-" * 60)

    for i, window in enumerate(windows):
        if i < args.start_from:
            continue

        print(f"  [{i+1}/{total}] "
              f"{window['window_start']:.0f}s–{window['window_end']:.0f}s ... ",
              end="", flush=True)

        result = tag_topics(window, model=args.model)
        print(f"'{result['topic_label']}' | {result['keywords'][:3]}")

        for idx in window["indices"]:
            seg = segments[idx]

            # topic_label: first window wins
            if not seg.get("topic_label"):
                seg["topic_label"] = result["topic_label"]

            # keywords: union across overlapping windows
            kw = set(seg.get("keywords", []))
            kw.update(result["keywords"])
            seg["keywords"] = sorted(kw)

            # filmmaking_aspects: union
            asp = set(seg.get("filmmaking_aspects", []))
            asp.update(result["filmmaking_aspects"])
            seg["filmmaking_aspects"] = sorted(asp)

        if args.sleep > 0:
            time.sleep(args.sleep)

        if (i + 1) % args.checkpoint == 0:
            with open(f"{args.out_dir}/segments_annotated.json", "w", encoding="utf-8") as f:
                json.dump(segments, f, ensure_ascii=False, indent=2)
            print(f"  ✓ Checkpoint saved at window {i+1}/{total}")

    with open(f"{args.out_dir}/segments_annotated.json", "w", encoding="utf-8") as f:
        json.dump(segments, f, ensure_ascii=False, indent=2)

    labelled = sum(1 for s in segments if s.get("topic_label"))
    print(f"\nStep 3 done. {labelled}/{len(segments)} segments have a topic_label.")
