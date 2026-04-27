#!/usr/bin/env python3
"""
Step 4 — Build vector index
Embeds every annotated segment and stores it in ChromaDB with full metadata.
The embedding text combines the original transcript with glossary tags,
keywords, and topic label for richer semantic search.

Uses a multilingual model because the interviews are German/English mixed.
"""

import json
import os
import warnings
import warnings
import argparse

os.environ["CUDA_VISIBLE_DEVICES"] = ""
warnings.filterwarnings("ignore", category=UserWarning, module="torch")

os.environ["CUDA_VISIBLE_DEVICES"] = ""
warnings.filterwarnings("ignore", category=UserWarning, module="torch")

import chromadb
from sentence_transformers import SentenceTransformer

# Multilingual model — handles German + English in the same embedding space
DEFAULT_EMBED_MODEL = "sentence-transformers/paraphrase-multilingual-mpnet-base-v2"


def build_rich_text(seg: dict) -> str:
    """
    Combine transcript text with all annotation fields into a single
    searchable string. This is what gets embedded — not just the raw speech.
    """
    parts = [seg["text"]]

    if seg.get("glossary_tags"):
        parts.append("Film terms: " + ", ".join(seg["glossary_tags"]))
    if seg.get("keywords"):
        parts.append("Keywords: " + ", ".join(seg["keywords"]))
    if seg.get("topic_label"):
        parts.append("Topic: " + seg["topic_label"])
    if seg.get("filmmaking_aspects"):
        parts.append("Aspects: " + ", ".join(seg["filmmaking_aspects"]))

    return " | ".join(parts)


def build_index(segments: list, db_path: str, embed_model: str,
                collection_name: str = "film_interviews",
                batch_size: int = 64) -> int:
    """Embed all segments and upsert into ChromaDB. Returns count stored."""

    print(f"Loading embedding model: {embed_model}  (device: cpu)")
    embedder = SentenceTransformer(embed_model, device="cpu")

    chroma = chromadb.PersistentClient(path=db_path)

    # Delete and recreate for a clean rebuild
    try:
        chroma.delete_collection(collection_name)
        print(f"Deleted existing collection '{collection_name}'")
    except Exception:
        pass

    collection = chroma.create_collection(
        name=collection_name,
        metadata={"hnsw:space": "cosine"}
    )

    # Build texts, ids, metadatas
    texts     = [build_rich_text(s) for s in segments]
    ids       = [f"seg_{i}" for i in range(len(segments))]
    metadatas = []

    for seg in segments:
        metadatas.append({
            "audio_filepath":     seg.get("audio_filepath", ""),
            "video_id":           seg.get("speakerID", ""),
            "start":              float(seg.get("start", 0)),
            "end":                float(seg.get("end", 0)),
            "duration":           float(seg.get("duration", 0)),
            "speaker":            seg.get("speakerNumber", ""),
            "detected_language":  seg.get("detected_language", ""),
            "topic_label":        seg.get("topic_label", ""),
            "glossary_tags":      json.dumps(seg.get("glossary_tags", [])),
            "keywords":           json.dumps(seg.get("keywords", [])),
            "filmmaking_aspects": json.dumps(seg.get("filmmaking_aspects", [])),
            # Store raw text separately so search results can show it
            "text":               seg.get("text", ""),
        })

    # Embed in batches
    print(f"Embedding {len(texts)} segments in batches of {batch_size}...")
    all_embeddings = []
    for i in range(0, len(texts), batch_size):
        batch = texts[i : i + batch_size]
        embs  = embedder.encode(batch, show_progress_bar=False).tolist()
        all_embeddings.extend(embs)
        print(f"  {min(i + batch_size, len(texts))}/{len(texts)} embedded")

    collection.add(
        ids=ids,
        embeddings=all_embeddings,
        documents=texts,
        metadatas=metadatas,
    )

    count = collection.count()
    print(f"Index built: {count} segments stored in '{db_path}' (collection: {collection_name})")
    return count


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out_dir",    default="output")
    parser.add_argument("--db_path",    default="./chroma_db")
    parser.add_argument("--embed_model",default=DEFAULT_EMBED_MODEL)
    parser.add_argument("--collection", default="film_interviews")
    parser.add_argument("--batch_size", type=int, default=64)
    args = parser.parse_args()

    with open(f"{args.out_dir}/segments_annotated.json", encoding="utf-8") as f:
        segments = json.load(f)

    build_index(segments, args.db_path, args.embed_model,
                args.collection, args.batch_size)

    print("\nStep 4 done. Vector index is ready for search.")
