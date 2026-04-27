#!/usr/bin/env python3
"""
validate_annotations.py
Quick quality-check on segments_annotated.json before building the index.

Shows:
  - % of segments with each annotation type
  - Top 20 most common glossary terms
  - Top 20 most common keywords
  - Top 10 filmmaking aspect distributions
  - Sample of annotated segments
"""

import json
import argparse
from collections import Counter


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out_dir", default="output")
    args = parser.parse_args()

    with open(f"{args.out_dir}/segments_annotated.json", encoding="utf-8") as f:
        segments = json.load(f)

    total = len(segments)
    print(f"\n{'='*60}")
    print(f"Annotation coverage — {total} segments total")
    print(f"{'='*60}\n")

    # Coverage
    has_glossary = sum(1 for s in segments if s.get("glossary_tags"))
    has_keywords = sum(1 for s in segments if s.get("keywords"))
    has_topic    = sum(1 for s in segments if s.get("topic_label"))
    has_aspects  = sum(1 for s in segments if s.get("filmmaking_aspects"))

    print(f"glossary_tags      : {has_glossary:>5} / {total}  ({100*has_glossary/total:.1f}%)")
    print(f"keywords           : {has_keywords:>5} / {total}  ({100*has_keywords/total:.1f}%)")
    print(f"topic_label        : {has_topic:>5}   / {total}  ({100*has_topic/total:.1f}%)")
    print(f"filmmaking_aspects : {has_aspects:>5} / {total}  ({100*has_aspects/total:.1f}%)")

    # Top glossary terms
    all_terms = Counter()
    for s in segments:
        for t in s.get("glossary_tags", []):
            all_terms[t] += 1

    print(f"\nTop 20 glossary terms:")
    for term, count in all_terms.most_common(20):
        bar = "█" * min(count, 40)
        print(f"  {term:<35} {count:>4}  {bar}")

    # Top keywords
    all_kw = Counter()
    for s in segments:
        for k in s.get("keywords", []):
            all_kw[k] += 1

    print(f"\nTop 20 keywords:")
    for kw, count in all_kw.most_common(20):
        bar = "█" * min(count, 40)
        print(f"  {kw:<35} {count:>4}  {bar}")

    # Filmmaking aspects
    all_asp = Counter()
    for s in segments:
        for a in s.get("filmmaking_aspects", []):
            all_asp[a] += 1

    print(f"\nFilmmaking aspect distribution:")
    for asp, count in all_asp.most_common():
        bar = "█" * min(count // 5, 40)
        print(f"  {asp:<25} {count:>5}  {bar}")

    # Sample: 5 segments with glossary tags
    print(f"\nSample annotated segments:")
    print("-" * 60)
    shown = 0
    for s in segments:
        if s.get("glossary_tags") and shown < 5:
            print(f"[{s['start']:.1f}s – {s['end']:.1f}s]  {s['speakerNumber']}")
            print(f"  Text    : {s['text'][:100]}")
            print(f"  Terms   : {s['glossary_tags']}")
            print(f"  Keywords: {s.get('keywords', [])[:5]}")
            print(f"  Topic   : {s.get('topic_label', '')}")
            print()
            shown += 1


if __name__ == "__main__":
    main()
