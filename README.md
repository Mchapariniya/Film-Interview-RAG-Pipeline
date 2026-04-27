# Film Interview RAG Pipeline — Run Guide

Claude API version — semantic search over film studies interview transcriptions
WhisperX to LLM Annotation to Vector Index to Search to Conversational Chat

---

## What this pipeline does

Takes video interview transcriptions from WhisperX and makes them searchable by meaning.
Type a question like "camera filming in difficult lighting" and get back the exact video
timestamps where that topic is discussed, plus an AI-generated summary of what was said.

---

## Files you need before starting

| File | Description |
|------|-------------|
| data.json | WhisperX transcription — speech segments with timestamps |
| Glossary_BordwellThompson.xlsx | 186 Bordwell-Thompson film studies terms |
| 01_prepare_data.py through 06_rag_chat.py | Pipeline scripts |
| requirements.txt | Python dependencies |

---

## Step 1 — Activate the environment

```bash
conda activate film-rag
```
If the environment does not exist yet, create it first:

```bash
conda create -n film-rag python=3.11 -y
conda activate film-rag
pip install -r requirements.txt
```
---

## Step 2 — Go to your pipeline folder

```bash
cd /local/scratch/mchapa/data-pipeline/film_rag_pipeline
```
---

## Step 3 — Confirm input files are present

```bash
ls data.json Glossary_BordwellThompson.xlsx
```
Both files must be in the current directory. If not, copy them here before continuing.

---

## Step 4 — Set your Anthropic API key

```bash
export ANTHROPIC_API_KEY="sk-ant-YOUR-KEY-HERE"
```
Get your key from console.anthropic.com, API Keys, Create Key.
Billing must be enabled under Settings, Billing before the key works.

Verify it is set:

```bash
echo $ANTHROPIC_API_KEY
```
Should print your key. If it prints nothing, repeat the export command above.

SECURITY WARNING: Never paste your API key into a chat, email, or shared document.
If you accidentally expose it, revoke it immediately at console.anthropic.com and create a new one.

---

## Step 5 — Check if annotation is already done

If you have already run the pipeline before, your segments_annotated.json may already
have annotations. Check before re-running the LLM steps (each takes approximately 30 minutes):

```bash
python3 -c "
import json
with open('output/segments_annotated.json') as f:
    segs = json.load(f)
has_tags = sum(1 for s in segs if s.get('glossary_tags'))
has_kw   = sum(1 for s in segs if s.get('keywords'))
print(f'Total segments:      {len(segs)}')
print(f'With glossary_tags:  {has_tags}')
print(f'With keywords:       {has_kw}')
"
```
If you see glossary_tags: 1430 and keywords: 3599 — annotation is complete, skip to Step 7.
If you see glossary_tags: 0 or keywords: 0 — run Step 6.

---

## Step 6 — Run annotation (skip if Step 5 showed complete)

### Stage 1: Parse data (~5 seconds, no LLM)

```bash
python 01_prepare_data.py
```
Expected output:
```bash
Loaded 3599 segments from data.json
Built 210 overlapping windows (window=45.0s, overlap=10.0s)
Loaded 186 glossary terms from Glossary_BordwellThompson.xlsx
Step 1 done. Files written to output/
```
### Stage 2: Glossary tagging (~30 minutes, uses Claude API)

```bash
python 02_glossary_tagger.py
```
Expected output:
```bash
[1/210] Glossary tagging 0s-44s ...  ['dream', 'memory']
[2/210] Glossary tagging 35s-79s ...  ['flashback', 'alignment']
...
Checkpoint saved at window 50/210
...
Step 2 done. 1430/3599 segments now have glossary_tags.
```
If interrupted, resume from the last checkpoint:
```bash
python 02_glossary_tagger.py --start_from 150
```
Replace 150 with the last checkpoint number shown in the terminal output.

### Stage 3: Topic and keyword tagging (~30 minutes, uses Claude API)

```bash
python 03_topic_tagger.py
```
Expected output:
```bash
[1/210] Topic tagging 0s-44s ...  'actor career beginnings' | ['acting', 'career']
[2/210] Topic tagging 35s-79s ...  'acting methodology schools' | ['Stanislavski', 'Meisner']
...
Step 3 done. 3599/3599 segments have a topic_label.
```
If interrupted, resume with:
```bash
python 03_topic_tagger.py --start_from 100
```
### Check annotation quality (recommended before building index)

```bash
python validate_annotations.py
```
You should see:
```bash
glossary_tags      :  1430 / 3599  (39.7%)
keywords           :  3599 / 3599  (100.0%)
topic_label        :  3599 / 3599  (100.0%)
filmmaking_aspects :  3599 / 3599  (100.0%)
```
Note: 39.7% glossary coverage is correct and expected. Many segments are short transitional
phrases like "Ja.", "Hm.", "Gut," that do not reference any film concept.

---

## Step 7 — Build the vector index (~5-10 minutes, CPU)

```bash
OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false \
  python 04_build_index.py --batch_size 8
```
Expected output:
```bash
Loading embedding model: sentence-transformers/paraphrase-multilingual-mpnet-base-v2  (device: cpu)
(First run will download ~420 MB - subsequent runs use the cache)
Deleted existing collection 'film_interviews' for clean rebuild
Embedding 3599 segments in batches of 8...
  8/3599 embedded
  ...
  3599/3599 embedded
Index built: 3599 segments stored
  Location:   ./chroma_db
Step 4 done. Vector index is ready for search.
```
If you get a ChromaDB error from a previous failed run, delete the old index and rebuild:
```bash
rm -rf chroma_db/
OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false \
  python 04_build_index.py --batch_size 8
```
Warning you can safely ignore:
```bash
Key: embeddings.position_ids | Status: UNEXPECTED
```
This does not affect embedding quality.

---

## Step 8 — Create the importable search module

Python cannot import a file whose name starts with a number. Run this once:

```bash
cp 05_search.py search.py
```
---

## Step 9 — Run search

```bash
python 05_search.py "camera position"
```
Example output:
```bash
Query: 'camera position'
======================================================================

#1  [57:23 -> 57:25]  score=0.5039  speaker=SPEAKER_00
   Topic:   Actor-camera relationship and filmmaking tools
   Terms:   crane shot, tracking shot
   Keys:    camera, crane, dolly, extension of body
   Text:    Am Set,

#2  [57:43 -> 57:45]  score=0.5018  speaker=SPEAKER_00
   Topic:   Actor-camera relationship and filmmaking tools
   Terms:   crane shot, tracking shot
   Keys:    camera, crane, dolly, extension of body
   Text:    also es wird eine Extension of my body in dem Moment,
```
### More search examples

```bash
# Get more results
python 05_search.py "acting method Stanislavski" --top_k 10

# Filter by filmmaking aspect
python 05_search.py "lighting on set" --aspect cinematography
python 05_search.py "editing technique" --aspect editing
python 05_search.py "directing actors" --aspect directing

# Filter by a specific glossary term
python 05_search.py "memory" --term "memory"
python 05_search.py "flashback structure" --term "flashback"

# Search in German
python 05_search.py "Kamerabewegung"
python 05_search.py "Rueckblende"

# Combine filters
python 05_search.py "technique" --aspect acting --term alignment
```
### Search score guide

| Score | Meaning |
|-------|---------|
| 0.70 to 1.00 | Strong match — segment is directly about your topic |
| 0.50 to 0.70 | Good match — related, may use different vocabulary |
| 0.30 to 0.50 | Partial match — shares themes but may be tangential |
| Below 0.30 | Weak match — probably not relevant |

---

## Step 10 — Run conversational RAG chat

```bash
OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false \
  PYTHONPATH=. python 06_rag_chat.py
```
You will see:
```bash
Film Interview RAG Chat
Type your question and press Enter. Type 'quit' to exit.

You:
```
Type your question and press Enter. The system retrieves the 5 most relevant segments
and sends them to Claude, which generates a timestamped answer in plain English.
Type quit to exit.

### Example conversation

```bash
You: What does the speaker say about the camera as an extension of the body?

Assistant: Based on the retrieved segments, the speaker makes a significant statement
           at [57:43-57:45], saying "also es wird eine Extension of my body in dem
           Moment" -- the camera becomes an extension of the body in that moment.
           This is discussed in the context of crane shots and tracking shots...

You: When is Stanislavski mentioned?

Assistant: Stanislavski is mentioned at [33:41-33:43] where the speaker says
           "Stanislavski, Meisner," placing both names together in a discussion
           tagged with 'acting method' and 'alignment'...

You: quit
Goodbye.
```
### Optional: retrieve more segments per question

```bash
PYTHONPATH=. python 06_rag_chat.py --top_k 8
```
---

## Troubleshooting

### ModuleNotFoundError: No module named 'search'

```bash
cp 05_search.py search.py
PYTHONPATH=. python 06_rag_chat.py
```
### cannot allocate memory for thread-local data

```bash
OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false \
  python 04_build_index.py --batch_size 8
```
### AuthenticationError from Claude API

Check your key is set correctly:
```bash
echo $ANTHROPIC_API_KEY
```
If empty, re-run the export command from Step 4.

### RateLimitError from Claude API

Add a sleep delay between API calls:
```bash
python 02_glossary_tagger.py --sleep 1.0
```
### Search returns no results or empty chroma_db

Stage 4 (build index) has not been run yet, or the chroma_db/ folder was deleted.
Re-run Step 7.

### Tagging job was interrupted

Find the last checkpoint in the terminal output, e.g. "Checkpoint saved at window 150/210".
Then resume:
```bash
python 02_glossary_tagger.py --start_from 150
python 03_topic_tagger.py    --start_from 150
```
---

## Are the timestamps accurate?

Yes. The start and end timestamps in the JSON come directly from WhisperX forced alignment
against the original MP4 audio track. The annotation pipeline never modifies these fields --
it only adds new annotation fields (glossary_tags, keywords, topic_label, filmmaking_aspects).

The timestamp returned by search maps exactly to the correct moment in the original video.

The only scenario where timestamps could be wrong is if the MP4 was trimmed or re-encoded
AFTER WhisperX had already processed it. Always use the same original file.

---

## Quick reference — all commands in order

```bash
# One-time setup
conda create -n film-rag python=3.11 -y
conda activate film-rag
pip install -r requirements.txt
cp 05_search.py search.py
export ANTHROPIC_API_KEY="sk-ant-..."

# Every time you process a new video
conda activate film-rag
cd /local/scratch/mchapa/data-pipeline/film_rag_pipeline
python 01_prepare_data.py
python 02_glossary_tagger.py
python 03_topic_tagger.py
python validate_annotations.py
OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false \
  python 04_build_index.py --batch_size 8

# Search
python 05_search.py "your query here"

# Chat
OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false \
  PYTHONPATH=. python 06_rag_chat.py
```