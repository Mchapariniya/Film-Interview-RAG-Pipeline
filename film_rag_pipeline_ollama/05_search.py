#!/usr/bin/env python3
"""
Step 5 — Search
Semantic search over the ChromaDB vector index.
No LLM required for search — pure vector similarity.
Can be used as a module (imported by 06_rag_chat.py) or run from CLI.

Usage:
    python 05_search.py "camera position"
    python 05_search.py "acting method Stanislavski" --top_k 8
    python 05_search.py "flashback" --aspect cinematography
    python 05_search.py "depth of field" --term "depth of field"
"""

import json
import argparse
import chromadb
from sentence_transformers import SentenceTransformer

DEFAULT_EMBED_MODEL = "sentence-transformers/paraphrase-multilingual-mpnet-base-v2"
DEFAULT_DB_PATH     = "./chroma_db"
DEFAULT_COLLECTION  = "film_interviews"

# Module-level singletons — loaded once, reused across calls
_embedder    = None
_collection  = None
_db_path     = DEFAULT_DB_PATH
_embed_model = DEFAULT_EMBED_MODEL
_coll_name   = DEFAULT_COLLECTION


def init(db_path: str = DEFAULT_DB_PATH,
         embed_model: str = DEFAULT_EMBED_MODEL,
         collection: str = DEFAULT_COLLECTION):
    """Explicitly initialise resources (optional — lazy init also works)."""
    global _embedder, _collection, _db_path, _embed_model, _coll_name
    _db_path     = db_path
    _embed_model = embed_model
    _coll_name   = collection
    _embedder    = SentenceTransformer(embed_model)
    chroma       = chromadb.PersistentClient(path=db_path)
    _collection  = chroma.get_collection(collection)


def _get_resources():
    global _embedder, _collection
    if _embedder is None:
        _embedder = SentenceTransformer(_embed_model)
    if _collection is None:
        chroma      = chromadb.PersistentClient(path=_db_path)
        _collection = chroma.get_collection(_coll_name)
    return _embedder, _collection


def fmt_time(seconds: float) -> str:
    """Format seconds as MM:SS or HH:MM:SS."""
    s = int(seconds)
    m, s = divmod(s, 60)
    h, m = divmod(m, 60)
    return f"{h:02d}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def search(query: str,
           top_k: int = 5,
           filter_aspect: str = None,
           filter_glossary_tag: str = None) -> list:
    """
    Search for video segments relevant to a query.

    Args:
        query               : Natural-language query (English or German)
        top_k               : Number of results to return
        filter_aspect       : Optional filter on filmmaking_aspects field
                              e.g. "acting", "cinematography"
        filter_glossary_tag : Optional filter — only return segments that
                              have this glossary term tagged

    Returns:
        List of result dicts with:
            rank, video_id, audio_filepath,
            start_sec, end_sec, start_fmt, end_fmt,
            speaker, text, topic_label,
            glossary_tags, keywords, filmmaking_aspects,
            score  (cosine similarity 0–1, higher = more relevant)
    """
    embedder, collection = _get_resources()

    query_embedding = embedder.encode([query]).tolist()

    # Build optional metadata filter
    where = None
    if filter_aspect and filter_glossary_tag:
        where = {
            "$and": [
                {"filmmaking_aspects": {"$contains": filter_aspect}},
                {"glossary_tags":      {"$contains": filter_glossary_tag}},
            ]
        }
    elif filter_aspect:
        where = {"filmmaking_aspects": {"$contains": filter_aspect}}
    elif filter_glossary_tag:
        where = {"glossary_tags": {"$contains": filter_glossary_tag}}

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=top_k,
        where=where,
        include=["documents", "metadatas", "distances"],
    )

    hits = []
    for i, (meta, dist) in enumerate(zip(
            results["metadatas"][0],
            results["distances"][0])):
        hits.append({
            "rank":               i + 1,
            "video_id":           meta.get("video_id", ""),
            "audio_filepath":     meta.get("audio_filepath", ""),
            "start_sec":          meta["start"],
            "end_sec":            meta["end"],
            "start_fmt":          fmt_time(meta["start"]),
            "end_fmt":            fmt_time(meta["end"]),
            "speaker":            meta.get("speaker", ""),
            "text":               meta.get("text", ""),
            "topic_label":        meta.get("topic_label", ""),
            "glossary_tags":      json.loads(meta.get("glossary_tags", "[]")),
            "keywords":           json.loads(meta.get("keywords", "[]")),
            "filmmaking_aspects": json.loads(meta.get("filmmaking_aspects", "[]")),
            "score":              round(1 - dist, 4),
        })

    return hits


def print_results(hits: list, query: str):
    print(f"\nQuery: '{query}'")
    print("=" * 70)
    for r in hits:
        print(f"\n#{r['rank']}  [{r['start_fmt']} → {r['end_fmt']}]  "
              f"score={r['score']}  speaker={r['speaker']}")
        print(f"   Topic:   {r['topic_label']}")
        print(f"   Terms:   {', '.join(r['glossary_tags']) or '—'}")
        print(f"   Keys:    {', '.join(r['keywords'][:5])}")
        print(f"   Text:    {r['text'][:150]}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Semantic search over film interview index.")
    parser.add_argument("query",   nargs="+", help="Search query")
    parser.add_argument("--top_k", type=int,  default=5)
    parser.add_argument("--aspect",default=None,
                        help="Filter by filmmaking aspect, e.g. acting")
    parser.add_argument("--term",  default=None,
                        help="Filter by glossary term, e.g. 'flashback'")
    parser.add_argument("--db_path",default=DEFAULT_DB_PATH)
    args = parser.parse_args()

    init(db_path=args.db_path)
    q    = " ".join(args.query)
    hits = search(q, top_k=args.top_k,
                  filter_aspect=args.aspect,
                  filter_glossary_tag=args.term)
    print_results(hits, q)
