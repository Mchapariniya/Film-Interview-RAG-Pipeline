# Film Interview RAG Pipeline — Ollama Edition
## Fully free, fully local, no API key required

Semantic search over film-studies interview transcriptions.  
A user searches **"camera position"** → the system returns the video and the exact
timestamps where that topic is discussed.

Everything runs on your own machine:
- **Ollama** handles all LLM calls (tagging, chat)
- **sentence-transformers** handles embeddings
- **ChromaDB** stores the vector index

No cloud services, no API keys, no ongoing costs.

---

## Architecture

```
data.json  +  Glossary_BordwellThompson.xlsx
        │
        ▼
01_prepare_data.py       — parse segments, build overlapping windows, load glossary
        │
        ▼
02_glossary_tagger.py    — Ollama tags each window with Bordwell-Thompson terms
        │  (tags written back into every segment in segments_annotated.json)
        ▼
03_topic_tagger.py       — Ollama extracts free keywords + topic labels
        │  (written back into segments_annotated.json)
        ▼
validate_annotations.py  — optional quality check before indexing
        │
        ▼
04_build_index.py        — embed segments → store in ChromaDB (sentence-transformers)
        │
        ▼
05_search.py             — semantic search CLI (no LLM, pure vector similarity)
06_rag_chat.py           — conversational RAG chat via Ollama
```

### What gets added to each segment

All annotations are written **into the original segment objects** in
`output/segments_annotated.json`. Every original field is preserved unchanged.
Three new fields are added:

```json
{
  "audio_filepath": "wav/data/video_reduced.wav",
  "text": "Stanislavski, Meisner,",
  "start": 2021.0,
  "end": 2023.02,
  "duration": 2.02,
  "detected_language": "en",
  "language_confidence": null,
  "speakerID": "data",
  "speakerNumber": "SPEAKER_00",
  "words": [...],

  "glossary_tags":      ["alignment", "acting method"],
  "keywords":           ["Stanislavski", "Meisner", "method acting"],
  "topic_label":        "acting methodology schools",
  "filmmaking_aspects": ["acting", "theory"]
}
```

---

## Step 0 — Install Ollama

### Linux / WSL
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

### macOS
Download from https://ollama.com/download

### Pull the recommended model
```bash
ollama pull qwen2.5:7b
```

`qwen2.5:7b` is the best choice for this project because:
- Excellent German + English bilingual capability (your data is mixed)
- Strong instruction following for structured JSON output
- 4.7 GB download, runs on 8 GB+ RAM (CPU) or 6 GB+ VRAM (GPU)
- Ollama automatically uses GPU if available, CPU otherwise

**Alternative models** (if you have less RAM):
```bash
ollama pull qwen2.5:3b      # 2.0 GB, lower quality
ollama pull llama3.2:3b     # 2.0 GB, less multilingual
```

**Higher quality** (if you have more RAM/VRAM):
```bash
ollama pull qwen2.5:14b     # 9.0 GB, better quality
ollama pull qwen2.5:32b     # 20 GB, best quality
```

### Start the Ollama server
```bash
ollama serve
```
Leave this running in a separate terminal. All pipeline scripts connect to it
at `http://localhost:11434`.

---

## Step 1 — Set up Python environment

```bash
# Create conda environment
conda create -n film-rag python=3.11 -y
conda activate film-rag

# Install dependencies (no GPU packages, no API SDK)
pip install -r requirements.txt
```

---

## Step 2 — Place your input files

Put these two files in the same directory as the scripts:
- `data.json`                        — transcription output from WhisperX pipeline
- `Glossary_BordwellThompson.xlsx`   — Bordwell-Thompson glossary

---

## Step 3 — Run the pipeline

```bash
# Make sure Ollama is running in another terminal:
#   ollama serve

# Step 1: parse inputs (~5 seconds, no LLM)
python 01_prepare_data.py

# Step 2: glossary tagging (~20-40 min for a 2.5-hour video)
python 02_glossary_tagger.py

# Step 3: topic/keyword tagging (~20-40 min)
python 03_topic_tagger.py

# Optional: check annotation quality before indexing
python validate_annotations.py

# Step 4: build vector index (~5-10 min, CPU embedding)
python 04_build_index.py

# Step 5: test search
python 05_search.py "camera position in film"
python 05_search.py "acting method Stanislavski" --top_k 8
python 05_search.py "flashback narrative structure"
python 05_search.py "lighting" --aspect cinematography

# Step 6: conversational chat
python 06_rag_chat.py
```

---

## Resuming interrupted tagging jobs

Steps 2 and 3 save checkpoints every 50 windows. If a job is interrupted,
resume from where it stopped using `--start_from`:

```bash
# Find the last checkpoint window from the output log, e.g. "Checkpoint saved at window 150"
python 02_glossary_tagger.py --start_from 150
python 03_topic_tagger.py    --start_from 150
```

---

## All CLI options

### 01_prepare_data.py
```
--json       data.json                      input transcription JSON
--glossary   Glossary_BordwellThompson.xlsx
--out_dir    output                         where to write intermediate files
--window     45.0                           window size in seconds
--overlap    10.0                           overlap between windows in seconds
```

### 02_glossary_tagger.py
```
--out_dir    output
--model      qwen2.5:7b    Ollama model to use
--checkpoint 50            save progress every N windows
--sleep      0.0           extra delay between calls (usually not needed)
--start_from 0             resume from window index
```

### 03_topic_tagger.py
```
--out_dir    output
--model      qwen2.5:7b
--checkpoint 50
--sleep      0.0
--start_from 0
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
--model      qwen2.5:7b
--top_k      5
--db_path    ./chroma_db
```

---

## Output files

| File | Description |
|------|-------------|
| `output/windows.json` | Temporary overlapping windows (used only during tagging) |
| `output/glossary.json` | Cleaned glossary (186 terms) |
| `output/segments_annotated.json` | **Main output** — original JSON + annotations |
| `chroma_db/` | ChromaDB vector index directory |

---

## Extending to multiple videos

The pipeline processes one video at a time but the index accumulates across runs.
To add a second video:
1. Run steps 1–3 on its `data.json` → produces its own `segments_annotated.json`
2. Run step 4 — new segments are added to the same ChromaDB collection
3. Steps 5 and 6 search across all videos automatically

---

## Performance expectations

| Hardware | Tagging speed (per window) | Notes |
|----------|---------------------------|-------|
| CPU only (8-core) | ~15-30 sec | Slow but works |
| CPU only (16-core) | ~8-15 sec | Acceptable |
| GPU 6-8 GB VRAM | ~2-5 sec | Recommended |
| GPU 16+ GB VRAM | ~1-2 sec | Fast |

For a 2.5-hour video (~200 windows), expect:
- With GPU: ~10-20 minutes per tagging step
- CPU only: ~50-100 minutes per tagging step

Embedding (step 4) always runs on CPU and takes ~5-10 minutes regardless.

---

## Troubleshooting

**"ERROR: Ollama server is not running"**
```bash
ollama serve   # run this in a separate terminal
```

**"ERROR: Model 'qwen2.5:7b' is not pulled"**
```bash
ollama pull qwen2.5:7b
```

**Empty glossary_tags after step 2**
The model may be returning malformed JSON. Try a larger model:
```bash
python 02_glossary_tagger.py --model qwen2.5:14b
```

**ChromaDB errors on step 4**
```bash
pip install --upgrade chromadb
```

**Slow tagging on CPU**
Use a smaller model to speed up, or run overnight:
```bash
python 02_glossary_tagger.py --model qwen2.5:3b
```

---

## Why qwen2.5:7b?

Your interviews are in German with English film terminology mixed in.
Qwen2.5 was specifically trained on large German and English corpora and
handles code-switching (mid-sentence language switches) well.
It also reliably outputs structured JSON when instructed — critical for
the tagging steps where we parse the model's response as JSON.
