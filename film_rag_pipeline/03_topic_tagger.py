#!/usr/bin/env python3
"""
Step 3 — Free keyword and topic tagging
For each overlapping window, asks Claude to generate:
  - topic_label: short English phrase summarising the window
  - keywords: open-ended terms (not constrained to the glossary)
  - filmmaking_aspects: category tags (acting, directing, cinematography, …)

All three fields are written back into every segment in segments_annotated.json.
"""

import json
import os
import time
import argparse
from anthropic import Anthropic

client = Anthropic()


def tag_topics(window: dict, retries: int = 3) -> dict:
    """Ask Claude for free topic/keyword annotation of a window."""
    prompt = f"""You are a film studies researcher analysing interview transcripts.
Extract topics and keywords from the excerpt below.
The interview may be in German, English, or a mix of both — return all output in English.

TRANSCRIPT ({window['window_start']:.0f}s – {window['window_end']:.0f}s):
{window['text']}

Return ONLY valid JSON with exactly this structure (no extra keys, no markdown):
{{
  "topic_label": "short English phrase, 3-6 words, describing the main topic",
  "keywords": ["keyword1", "keyword2", "keyword3"],
  "filmmaking_aspects": ["acting", "directing", "cinematography", "editing",
                          "sound", "production", "script", "theory", "biography"]
}}
- keywords: 3-8 specific terms mentioned or strongly implied
- filmmaking_aspects: include ONLY the aspects actually discussed in the excerpt"""

    for attempt in range(retries):
        try:
            resp = client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=300,
                messages=[{"role": "user", "content": prompt}]
            )
            raw = resp.content[0].text.strip()
            if "```" in raw:
                raw = raw.split("```")[1].strip()
                if raw.startswith("json"):
                    raw = raw[4:].strip()
            return json.loads(raw)
        except Exception as e:
            print(f"    Warning: attempt {attempt+1} failed ({e}). Retrying...")
            time.sleep(2 ** attempt)
    return {"topic_label": "", "keywords": [], "filmmaking_aspects": []}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out_dir",    default="output")
    parser.add_argument("--sleep",      type=float, default=0.3)
    parser.add_argument("--checkpoint", type=int,   default=50)
    args = parser.parse_args()

    with open(f"{args.out_dir}/segments_annotated.json", encoding="utf-8") as f:
        segments = json.load(f)
    with open(f"{args.out_dir}/windows.json") as f:
        windows = json.load(f)

    total = len(windows)

    for i, window in enumerate(windows):
        print(f"  [{i+1}/{total}] Topic tagging "
              f"{window['window_start']:.0f}s–{window['window_end']:.0f}s ...", end=" ")

        result = tag_topics(window)
        print(f"'{result.get('topic_label', '')}' | {result.get('keywords', [])[:3]}")

        for idx in window["indices"]:
            seg = segments[idx]

            # topic_label: first window assignment wins (most specific context)
            if not seg.get("topic_label"):
                seg["topic_label"] = result.get("topic_label", "")

            # keywords: union across overlapping windows
            kw = set(seg.get("keywords", []))
            kw.update(result.get("keywords", []))
            seg["keywords"] = sorted(kw)

            # filmmaking_aspects: union
            asp = set(seg.get("filmmaking_aspects", []))
            asp.update(result.get("filmmaking_aspects", []))
            seg["filmmaking_aspects"] = sorted(asp)

        time.sleep(args.sleep)

        if (i + 1) % args.checkpoint == 0:
            with open(f"{args.out_dir}/segments_annotated.json", "w", encoding="utf-8") as f:
                json.dump(segments, f, ensure_ascii=False, indent=2)
            print(f"  Checkpoint saved at window {i+1}/{total}")

    with open(f"{args.out_dir}/segments_annotated.json", "w", encoding="utf-8") as f:
        json.dump(segments, f, ensure_ascii=False, indent=2)

    labelled = sum(1 for s in segments if s.get("topic_label"))
    print(f"\nStep 3 done. {labelled}/{len(segments)} segments have a topic_label.")
