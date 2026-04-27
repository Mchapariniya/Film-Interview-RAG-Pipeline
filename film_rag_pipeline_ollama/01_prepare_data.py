#!/usr/bin/env python3
"""
Step 1 — Data preparation
Loads the transcription JSON and glossary XLSX, builds overlapping windows
(for context-rich LLM tagging), and saves intermediate files.

No LLM calls in this step — runs instantly, no dependencies on Ollama.
"""

import json
import os
import argparse
import pandas as pd


def load_segments(json_path: str) -> list:
    """Load data.json exactly as-is — every original field is preserved."""
    with open(json_path, encoding="utf-8") as f:
        data = json.load(f)
    print(f"Loaded {len(data)} segments from {json_path}")
    return data


def make_windows(segments: list, window_secs: float = 45.0,
                 overlap_secs: float = 10.0) -> list:
    """
    Build overlapping time windows for LLM tagging.

    Each window stores the INDEX list of the original segments it covers,
    so annotations can be written back into the original list after tagging.
    Windows are NOT a replacement for segments — they are a temporary
    grouping used only during the tagging phase.
    """
    windows = []
    i = 0
    while i < len(segments):
        win_start = segments[i]["start"]
        win_end   = win_start + window_secs

        indices = [
            j for j in range(i, len(segments))
            if segments[j]["start"] < win_end
        ]
        if not indices:
            i += 1
            continue

        combined_text = " ".join(segments[j]["text"] for j in indices)
        windows.append({
            "indices":      indices,           # back-reference into segments list
            "window_start": segments[indices[0]]["start"],
            "window_end":   segments[indices[-1]]["end"],
            "text":         combined_text,
        })

        next_start = win_start + window_secs - overlap_secs
        while i < len(segments) and segments[i]["start"] < next_start:
            i += 1

    print(f"Built {len(windows)} overlapping windows "
          f"(window={window_secs}s, overlap={overlap_secs}s)")
    return windows


def load_glossary(xlsx_path: str) -> list:
    """Load Bordwell-Thompson glossary, keeping only rows that have a term."""
    df = pd.read_excel(xlsx_path)
    df = df[df["Term_EN"].notna()].copy()

    terms = []
    for _, row in df.iterrows():
        terms.append({
            "term_en":     str(row["Term_EN"]).strip(),
            "term_de":     str(row["Term_DE"]).strip() if pd.notna(row.get("Term_DE")) else "",
            "field":       str(row["Field"]).strip()   if pd.notna(row.get("Field"))   else "",
            "register":    str(row["Register"]).strip()if pd.notna(row.get("Register"))else "",
            "description": str(row.get("Description English", "")).strip()
                           if pd.notna(row.get("Description English")) else "",
        })

    print(f"Loaded {len(terms)} glossary terms from {xlsx_path}")
    return terms


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Parse transcription JSON and glossary XLSX into pipeline-ready files."
    )
    parser.add_argument("--json",     default="data.json",
                        help="Input transcription JSON (default: data.json)")
    parser.add_argument("--glossary", default="Glossary_BordwellThompson.xlsx",
                        help="Bordwell-Thompson glossary XLSX")
    parser.add_argument("--out_dir",  default="output",
                        help="Output directory (default: output/)")
    parser.add_argument("--window",   type=float, default=45.0,
                        help="Window size in seconds (default: 45)")
    parser.add_argument("--overlap",  type=float, default=10.0,
                        help="Overlap between windows in seconds (default: 10)")
    args = parser.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)

    segments = load_segments(args.json)
    windows  = make_windows(segments, args.window, args.overlap)
    glossary = load_glossary(args.glossary)

    with open(f"{args.out_dir}/windows.json", "w", encoding="utf-8") as f:
        json.dump(windows, f, ensure_ascii=False, indent=2)

    with open(f"{args.out_dir}/glossary.json", "w", encoding="utf-8") as f:
        json.dump(glossary, f, ensure_ascii=False, indent=2)

    # Save initial annotated copy (identical to input — annotations added in steps 2 & 3)
    with open(f"{args.out_dir}/segments_annotated.json", "w", encoding="utf-8") as f:
        json.dump(segments, f, ensure_ascii=False, indent=2)

    print(f"\nStep 1 done. Files written to '{args.out_dir}/'")
    print(f"  windows.json             ({len(windows)} windows)")
    print(f"  glossary.json            ({len(glossary)} terms)")
    print(f"  segments_annotated.json  ({len(segments)} segments, unannotated)")
