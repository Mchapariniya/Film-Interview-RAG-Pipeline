#!/usr/bin/env python3
"""
Step 2 — Glossary term tagging
For each overlapping window, asks Claude to identify which Bordwell-Thompson
glossary terms are discussed. Writes the tags back into every segment in
segments_annotated.json — preserving all original fields.
"""

import json
import os
import time
import argparse
from anthropic import Anthropic

client = Anthropic()  # reads ANTHROPIC_API_KEY from environment


def build_glossary_reference(glossary: list) -> str:
    """Format glossary as a compact list for the LLM prompt."""
    lines = []
    for g in glossary:
        line = f"- {g['term_en']}"
        if g["term_de"]:
            line += f" (DE: {g['term_de']})"
        if g["field"]:
            line += f" [{g['field']}]"
        lines.append(line)
    return "\n".join(lines)


def tag_window(window: dict, glossary_ref: str, retries: int = 3) -> list:
    """Ask Claude which glossary terms appear in a window. Returns list of term strings."""
    prompt = f"""You are a film studies expert. Identify which Bordwell-Thompson glossary terms \
are discussed or clearly referenced in this interview transcript excerpt.
The interview may be in German, English, or a mix of both.

GLOSSARY TERMS (English name, German equivalent, field):
{glossary_ref}

TRANSCRIPT ({window['window_start']:.0f}s – {window['window_end']:.0f}s):
{window['text']}

Return ONLY a JSON array of matched term names in English, exactly as they appear in the glossary.
If none match, return an empty array.
Example: ["flashback", "depth of field", "montage sequence"]"""

    for attempt in range(retries):
        try:
            resp = client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=300,
                messages=[{"role": "user", "content": prompt}]
            )
            raw = resp.content[0].text.strip()
            # Strip markdown fences if present
            if "```" in raw:
                raw = raw.split("```")[1].strip()
                if raw.startswith("json"):
                    raw = raw[4:].strip()
            return json.loads(raw)
        except Exception as e:
            print(f"    Warning: attempt {attempt+1} failed ({e}). Retrying...")
            time.sleep(2 ** attempt)
    return []


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out_dir",   default="output")
    parser.add_argument("--sleep",     type=float, default=0.3,
                        help="Seconds to sleep between API calls")
    parser.add_argument("--checkpoint",type=int,   default=50,
                        help="Save checkpoint every N windows")
    args = parser.parse_args()

    with open(f"{args.out_dir}/segments_annotated.json", encoding="utf-8") as f:
        segments = json.load(f)
    with open(f"{args.out_dir}/windows.json") as f:
        windows = json.load(f)
    with open(f"{args.out_dir}/glossary.json") as f:
        glossary = json.load(f)

    glossary_ref = build_glossary_reference(glossary)
    total = len(windows)

    for i, window in enumerate(windows):
        print(f"  [{i+1}/{total}] Glossary tagging "
              f"{window['window_start']:.0f}s–{window['window_end']:.0f}s ...", end=" ")

        tags = tag_window(window, glossary_ref)
        print(f"{tags}")

        # Write tags back into EVERY segment that belongs to this window.
        # Segments in overlapping regions accumulate tags from both windows (union).
        for idx in window["indices"]:
            existing = set(segments[idx].get("glossary_tags", []))
            existing.update(tags)
            segments[idx]["glossary_tags"] = sorted(existing)

        time.sleep(args.sleep)

        if (i + 1) % args.checkpoint == 0:
            with open(f"{args.out_dir}/segments_annotated.json", "w", encoding="utf-8") as f:
                json.dump(segments, f, ensure_ascii=False, indent=2)
            print(f"  Checkpoint saved at window {i+1}/{total}")

    # Final save — all original fields preserved, glossary_tags added
    with open(f"{args.out_dir}/segments_annotated.json", "w", encoding="utf-8") as f:
        json.dump(segments, f, ensure_ascii=False, indent=2)

    tagged_count = sum(1 for s in segments if s.get("glossary_tags"))
    print(f"\nStep 2 done. {tagged_count}/{len(segments)} segments now have glossary_tags.")
