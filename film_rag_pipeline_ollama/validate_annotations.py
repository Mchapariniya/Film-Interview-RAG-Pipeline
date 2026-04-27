#!/usr/bin/env python3
"""
validate_annotations.py
Quality check on segments_annotated.json before building the index.
Run this after steps 2 & 3 to verify annotation coverage and quality.

Shows:
  - % of segments with each annotation type
  - Top 20 most common glossary terms
  - Top 20 most common keywords
  - Filmmaking aspect distribution
  - 5 sample annotated segments
"""

import json
import argparse
from collections import Counter


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out_dir", default="output")
    args = parser.parse_args()

    path = f"{args.out_dir}/segments_annotated.json"
    with open(path, encoding="utf-8") as f:
        segments = json.load(f)

    total = len(segments)
    print(f"\n{'='*60}")
    print(f"Annotation coverage  —  {total} segments total")
    print(f"Source: {path}")
    print(f"{'='*60}\n")

    # Coverage stats
    has_glossary = sum(1 for s in segments if s.get("glossary_tags"))
    has_keywords = sum(1 for s in segments if s.get("keywords"))
    has_topic    = sum(1 for s in segments if s.get("topic_label"))
    has_aspects  = sum(1 for s in segments if s.get("filmmaking_aspects"))

    print(f"  glossary_tags      : {has_glossary:>5} / {total}  "
          f"({100*has_glossary/total:.1f}%)")
    print(f"  keywords           : {has_keywords:>5} / {total}  "
          f"({100*has_keywords/total:.1f}%)")
    print(f"  topic_label        : {has_topic:>5} / {total}  "
          f"({100*has_topic/total:.1f}%)")
    print(f"  filmmaking_aspects : {has_aspects:>5} / {total}  "
          f"({100*has_aspects/total:.1f}%)")

    # Top glossary terms
    all_terms = Counter()
    for s in segments:
        for t in s.get("glossary_tags", []):
            all_terms[t] += 1

    if all_terms:
        print(f"\nTop 20 glossary terms:")
        for term, count in all_terms.most_common(20):
            bar = "█" * min(count, 40)
            print(f"  {term:<38} {count:>4}  {bar}")
    else:
        print("\nNo glossary tags found yet — run step 2 first.")

    # Top keywords
    all_kw = Counter()
    for s in segments:
        for k in s.get("keywords", []):
            all_kw[k] += 1

    if all_kw:
        print(f"\nTop 20 keywords:")
        for kw, count in all_kw.most_common(20):
            bar = "█" * min(count, 40)
            print(f"  {kw:<38} {count:>4}  {bar}")
    else:
        print("\nNo keywords found yet — run step 3 first.")

    # Filmmaking aspects
    all_asp = Counter()
    for s in segments:
        for a in s.get("filmmaking_aspects", []):
            all_asp[a] += 1

    if all_asp:
        print(f"\nFilmmaking aspect distribution:")
        for asp, count in all_asp.most_common():
            bar = "█" * min(count // max(total // 100, 1), 40)
            print(f"  {asp:<25} {count:>5}  {bar}")

    # Sample annotated segments
    print(f"\n{'─'*60}")
    print("5 sample annotated segments:")
    print(f"{'─'*60}")
    shown = 0
    for s in segments:
        if s.get("glossary_tags") and shown < 5:
            print(f"\n[{s['start']:.1f}s – {s['end']:.1f}s]  {s['speakerNumber']}")
            print(f"  Text    : {s['text'][:120]}")
            print(f"  Terms   : {s.get('glossary_tags', [])}")
            print(f"  Keywords: {s.get('keywords', [])[:6]}")
            print(f"  Topic   : {s.get('topic_label', '')}")
            shown += 1

    if shown == 0:
        print("No annotated segments found yet.")


if __name__ == "__main__":
    main()
