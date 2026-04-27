# Film Interview RAG Pipeline

Semantic search over film-studies interview transcriptions.  
A user searches "camera position" → the system returns the video and exact timestamps
where that topic is discussed.

---

## How it works

```
data.json  +  Glossary_BordwellThompson.xlsx
        │
        ▼
01_prepare_data.py       — parse segments, build overlapping windows, load glossary
        │
        ▼
02_glossary_tagger.py    — LLM tags each window with Bordwell-Thompson terms
        │  (tags written back into every segment in segments_annotated.json)
        ▼
03_topic_tagger.py       — LLM extracts free keywords + topic labels
        │  (written back into segments_annotated.json)
        ▼
validate_annotations.py  — optional quality check before indexing
        │
        ▼
04_build_index.py        — embed segments → store in ChromaDB
        │
        ▼
05_search.py             — semantic search CLI
06_rag_chat.py           — conversational RAG (multi-turn chat with Claude)
```

### Key design principle
All annotations are written **back into the original segment objects** in
`output/segments_annotated.json`. Every original field (`audio_filepath`, `text`,
`start`, `end`, `duration`, `speakerID`, `speakerNumber`, `words`, …) is preserved.
Three new fields are added per segment:

```json
{
  "...all original fields unchanged...",
  "glossary_tags":      ["flashback", "depth of field"],
  "keywords":           ["Stanislavski", "method acting", "rehearsal"],
  "topic_label":        "acting methodology schools",
  "filmmaking_aspects": ["acting", "directing"]
}
```

---

## Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Set your Anthropic API key
```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```

### 3. Place your input files in the same directory
- `data.json`                       — transcription output from the WhisperX pipeline
- `Glossary_BordwellThompson.xlsx`  — Bordwell-Thompson glossary

---

## Run the pipeline

```bash
# Step 1 — parse inputs (fast, ~5 seconds)
python 01_prepare_data.py

# Step 2 — glossary tagging (~15-30 min depending on video length)
python 02_glossary_tagger.py

# Step 3 — free topic tagging (~15-30 min)
python 03_topic_tagger.py

# Optional — check annotation quality before indexing
python validate_annotations.py

# Step 4 — build vector index (~5-10 min)
python 04_build_index.py

# Step 5 — test search from the command line
python 05_search.py "camera position in film"
python 05_search.py "acting method Stanislavski" --top_k 8
python 05_search.py "flashback narrative structure"
python 05_search.py "lighting scheme" --aspect cinematography

# Step 6 — conversational chat interface
python 06_rag_chat.py
```

---

## All CLI options

### 01_prepare_data.py
```
--json       data.json                    input transcription JSON
--glossary   Glossary_BordwellThompson.xlsx
--out_dir    output                       where to write intermediate files
--window     45.0                         window size in seconds
--overlap    10.0                         overlap between windows in seconds
```

### 02_glossary_tagger.py / 03_topic_tagger.py
```
--out_dir    output
--sleep      0.3    seconds between API calls (rate limiting)
--checkpoint 50     save progress every N windows
```

### 04_build_index.py
```
--out_dir    output
--db_path    ./chroma_db
--embed_model sentence-transformers/paraphrase-multilingual-mpnet-base-v2
--collection film_interviews
--batch_size 64
```

### 05_search.py
```
python 05_search.py QUERY [--top_k 5] [--aspect acting] [--term flashback] [--db_path ./chroma_db]
```

### 06_rag_chat.py
```
--top_k    5     number of segments retrieved per turn
--db_path  ./chroma_db
```

---

## Output files

| File | Description |
|------|-------------|
| `output/windows.json` | Temporary overlapping windows used for tagging (not the final data) |
| `output/glossary.json` | Cleaned glossary (186 terms) |
| `output/segments_annotated.json` | **Main output** — original JSON with annotations added |
| `chroma_db/` | ChromaDB vector index directory |

---

## Extending to multiple videos

The pipeline is designed for one video at a time, but the index accumulates.
To add a second video:
1. Run steps 1–3 on its `data.json` → produces its own `segments_annotated.json`
2. Run step 4 with `--collection film_interviews` — new segments are added to the
   same ChromaDB collection
3. Steps 5 and 6 search across all videos automatically

---

## Embedding model note

`paraphrase-multilingual-mpnet-base-v2` handles German and English in the same
vector space, which is important because your transcripts contain mixed-language
speech. A query in English ("camera movement") will match segments where someone
says "Kamerabewegung" in German.
