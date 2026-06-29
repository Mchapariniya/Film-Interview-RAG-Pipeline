  
**Film Interview RAG Pipeline**

**Complete Setup & Usage Guide**

*From zero to a working search system — step by step*

WhisperX  →  LLM Annotation  →  Vector Index  →  Semantic Search  →  RAG Chat

| Python 3.11 | Claude API / Ollama | ChromaDB | sentence-transformers |
| :---: | :---: | :---: | :---: |

# **0\.  Overview — what this guide covers**

This guide walks you through setting up and running the Film Interview RAG Search Pipeline completely from scratch — from installing dependencies on a fresh machine to running conversational search over your interview transcriptions.

Each section covers one stage of the pipeline. Every command is shown exactly as you should type it. Every file that gets created is listed. Every error you might hit has a fix.

## **What the pipeline does**

It takes video interview transcriptions (produced by WhisperX) and makes them searchable by meaning, not just keywords. A researcher types a natural-language question — such as 'camera filming in difficult lighting' — and receives the exact video timestamps where that topic is discussed, with an AI-generated summary of what was said.

## **The six stages**

| Stage | What happens |
| :---- | :---- |
| 0 — Prerequisites | Install software, create conda environment, get API key |
| 1 — Prepare data | Parse transcription JSON and glossary XLSX, build windows |
| 2 — Glossary tagging | LLM reads each window and tags Bordwell-Thompson film terms |
| 3 — Topic tagging | LLM extracts free keywords and topic labels |
| 4 — Build index | Embed all annotated segments into ChromaDB vector database |
| 5 — Search | Semantic search by meaning across all segments |
| 6 — RAG chat | Conversational question-answering with timestamp citations |

## **Input files required**

| File | Description |
| :---- | :---- |
| data.json | Transcription output from WhisperX — 3,599 speech segments with word-level timestamps |
| Glossary\_BordwellThompson.xlsx | 186 film studies terms (English \+ German) from Bordwell-Thompson |

## **Files the pipeline creates**

| File | Created by |
| :---- | :---- |
| output/windows.json | Stage 1 — overlapping 45-second windows for LLM context |
| output/glossary.json | Stage 1 — cleaned glossary as JSON |
| output/segments\_annotated.json | Stages 1-3 — original JSON \+ 4 annotation fields added |
| search.py | Copy of 05\_search.py — needed so 06\_rag\_chat.py can import it |
| chroma\_db/ | Stage 4 — vector index directory |

| Critical: timestamps are always safe |
| :---- |
|  |
| The start/end timestamps come from WhisperX forced alignment against the MP4 audio. |
| The annotation pipeline NEVER modifies these fields. It only adds new annotation fields. |
| The timestamp you get from search maps directly to the correct moment in the original video. |

# **1\.  Prerequisites — one-time setup**

## **1.1  Install Miniconda (if not already installed)**

Miniconda is the Python environment manager. Skip this if you already have conda.

| \# Download Miniconda installer (Linux) |
| :---- |
| wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86\_64.sh |
|  |
| \# Run the installer |
| bash Miniconda3-latest-Linux-x86\_64.sh |
|  |
| \# Reload shell |
| source \~/.bashrc |
|  |
| \# Verify |
| conda \--version |

## **1.2  Create the film-rag conda environment**

This environment is separate from your DAVA/WhisperX environment. It has lighter dependencies and does not need GPU packages.

| \# Create environment with Python 3.11 |
| :---- |
| conda create \-n film-rag python=3.11 \-y |
|  |
| \# Activate it |
| conda activate film-rag |
|  |
| \# Verify Python version |
| python \--version |
| \# Should print: Python 3.11.x |

*Always run 'conda activate film-rag' before any pipeline command in a new terminal session.*

## **1.3  Install Python dependencies**

Navigate to your pipeline folder first, then install:

| cd /path/to/film\_rag\_pipeline |
| :---- |
|  |
| pip install \-r requirements.txt |
|  |
| \# requirements.txt contains: |
| \#   anthropic\>=0.28.0          (Claude API — for API version only) |
| \#   chromadb\>=0.5.0            (vector database) |
| \#   sentence-transformers\>=2.7 (multilingual embeddings) |
| \#   pandas\>=2.0.0              (data handling) |
| \#   openpyxl\>=3.1.0            (reading .xlsx files) |
| \#   requests\>=2.31.0           (for Ollama version only) |

## **1.4  Get your API key (Claude API version only)**

If you are using the Claude API version of the pipeline:

* Go to console.anthropic.com

* Sign in or create an account

* Navigate to API Keys in the left sidebar

* Click Create Key, give it a name, copy the key

* Add your card under Settings \> Billing (required before the key works)

| \# Set the key in your terminal session |
| :---- |
| export ANTHROPIC\_API\_KEY='sk-ant-...' |
|  |
| \# To make it permanent, add to your shell config: |
| echo 'export ANTHROPIC\_API\_KEY="sk-ant-..."' \>\> \~/.bashrc |
| source \~/.bashrc |
| **Security warning** |
|  |
| Never paste your API key into a chat, email, or shared document. |
| If you accidentally expose it publicly, revoke it immediately at console.anthropic.com |
| and create a new one. Exposed keys can be used by others and charge your account. |

## **1.5  Install Ollama (free local version only)**

If you are using the Ollama version instead of the Claude API, install and start Ollama:

| \# Install Ollama (Linux) |
| :---- |
| curl \-fsSL https://ollama.com/install.sh | sh |
|  |
| \# Pull the recommended model (4.7 GB download, one time only) |
| ollama pull qwen2.5:7b |
|  |
| \# Start the Ollama server (keep this running in a separate terminal) |
| ollama serve |
|  |
| \# Verify it is running |
| curl http://localhost:11434/api/tags |

## **1.6  Create the search.py module**

The chat script (06\_rag\_chat.py) imports from a module called 'search'. Python cannot import a file whose name starts with a number, so you must create a copy:

| cd /path/to/film\_rag\_pipeline |
| :---- |
| cp 05\_search.py search.py |

*Do this once. You do not need to repeat it unless 05\_search.py is updated.*

## **1.7  Set thread limits for shared servers**

If you are running on a shared HPC server (like the habra server used in this project), add these environment variables to prevent memory allocation errors. Add them to your \~/.bashrc:

| echo 'export CUDA\_VISIBLE\_DEVICES=""'   \>\> \~/.bashrc |
| :---- |
| echo 'export OMP\_NUM\_THREADS=1'          \>\> \~/.bashrc |
| echo 'export MKL\_NUM\_THREADS=1'          \>\> \~/.bashrc |
| echo 'export OPENBLAS\_NUM\_THREADS=1'     \>\> \~/.bashrc |
| echo 'export TOKENIZERS\_PARALLELISM=false' \>\> \~/.bashrc |
| source \~/.bashrc |

*These force embedding to run on CPU rather than GPU. The GPU driver on the server is too old for the installed PyTorch version. Embedding 3,599 segments on CPU takes about 5-10 minutes — acceptable.*

# **2\.  Stage 1 — Prepare data**

| 1 | 01\_prepare\_data.py Parse transcription JSON \+ glossary XLSX. Build overlapping windows. No LLM calls. Runs in \~5 seconds. |
| :---: | :---- |

## **What this stage does**

It reads your two input files and creates three intermediate files in the output/ directory. The key task is grouping the short 2-5 second speech segments into overlapping 45-second windows. These windows give the LLM enough context to understand what is being discussed — a single segment like 'Stanislavski, Meisner,' is meaningless alone but clear in a 45-second window of surrounding speech.

### **Why overlapping windows?**

The overlap (10 seconds by default) ensures that a topic discussed across a window boundary is not missed. If a speaker starts talking about flashbacks at second 44 and continues until second 52, a non-overlapping 45-second window would split that discussion. With 10-second overlap, both the window ending at 45s and the window starting at 35s will capture it, and the tags from both windows are merged (union) into every segment they cover.

## **Run the command**

| conda activate film-rag |
| :---- |
| cd /path/to/film\_rag\_pipeline |
|  |
| python 01\_prepare\_data.py |
|  |
| \# With custom paths if needed: |
| python 01\_prepare\_data.py \\ |
|   \--json data.json \\ |
|   \--glossary Glossary\_BordwellThompson.xlsx \\ |
|   \--out\_dir output \\ |
|   \--window 45.0 \\ |
|   \--overlap 10.0 |

## **Expected terminal output**

| Loaded 3599 segments from data.json |
| :---- |
| Built 210 overlapping windows (window=45.0s, overlap=10.0s) |
| Loaded 186 glossary terms from Glossary\_BordwellThompson.xlsx |
|  |
| Step 1 done. Files written to 'output/' |
|   windows.json             (210 windows) |
|   glossary.json            (186 terms) |
|   segments\_annotated.json  (3599 segments, unannotated) |

## **Files created**

| File | Contents |
| :---- | :---- |
| output/windows.json | 210 overlapping windows. Each window stores: the combined text of all segments inside it, the start/end timestamps, and — critically — the list of INDICES of segments it covers. These indices are used in stages 2 and 3 to write annotations back to the correct segments. |
| output/glossary.json | 186 Bordwell-Thompson terms, each with: term\_en, term\_de, field, register, description. |
| output/segments\_annotated.json | Identical copy of data.json at this point. Annotation fields will be added by stages 2 and 3\. |

## **Arguments reference**

| Argument | Default / Description |
| :---- | :---- |
| \--json | data.json — path to WhisperX transcription JSON |
| \--glossary | Glossary\_BordwellThompson.xlsx — path to glossary file |
| \--out\_dir | output — directory where intermediate files are written |
| \--window | 45.0 — window size in seconds. Larger \= more context for LLM but slower |
| \--overlap | 10.0 — overlap between consecutive windows in seconds |

# **3\.  Stage 2 — Glossary term tagging**

| 2 | 02\_glossary\_tagger.py LLM identifies Bordwell-Thompson terms in each window. Tags written back into every segment. \~20-40 min. |
| :---: | :---- |

## **What this stage does**

For each of the 210 windows, it sends the window's combined transcript text to the LLM along with all 186 Bordwell-Thompson terms. The LLM returns a JSON array of which terms are discussed. Those terms are then written into the 'glossary\_tags' field of every segment that belongs to that window.

For segments that appear in two overlapping windows (because of the 10-second overlap), the tags from both windows are merged — the final glossary\_tags list is the union of both windows' results.

## **Run the command**

| \# Claude API version: |
| :---- |
| python 02\_glossary\_tagger.py |
|  |
| \# Ollama version: |
| python 02\_glossary\_tagger.py \--model qwen2.5:7b |
|  |
| \# With slower rate limiting (if you hit API rate limits): |
| python 02\_glossary\_tagger.py \--sleep 1.0 |
|  |
| \# Resume from window 150 if interrupted: |
| python 02\_glossary\_tagger.py \--start\_from 150 |

## **Expected terminal output**

|   \[1/210\] Glossary tagging 0s-44s ...  \['dream', 'memory'\] |
| :---- |
|   \[2/210\] Glossary tagging 35s-79s ...  \['flashback', 'alignment'\] |
|   \[3/210\] Glossary tagging 70s-113s ...  \[\] |
|   \[4/210\] Glossary tagging 105s-148s ...  \['close-up', 'crane shot'\] |
|   ... |
|   Checkpoint saved at window 50/210 |
|   ... |
| Step 2 done. 1430/3599 segments now have glossary\_tags. |

## **What gets added to segments\_annotated.json**

| { |
| :---- |
|   "text":  "Stanislavski, Meisner,", |
|   "start": 2021.0, |
|   "end":   2023.02, |
|   "words": \[...\], |
|   ...all original fields unchanged... |
|  |
|   "glossary\_tags": \["alignment", "acting method"\]   \<- NEW FIELD ADDED |
| } |

## **Arguments reference**

| Argument | Default / Description |
| :---- | :---- |
| \--out\_dir | output — directory with windows.json and segments\_annotated.json |
| \--model | qwen2.5:7b — Ollama model to use (Ollama version only) |
| \--sleep | 0.0 — extra seconds to wait between API calls (for rate limiting) |
| \--checkpoint | 50 — save progress every N windows |
| \--start\_from | 0 — resume from this window index if interrupted |

| How to resume if the job is interrupted |
| :---- |
|  |
| The script saves a checkpoint every 50 windows. Look at the terminal output for |
| the last 'Checkpoint saved at window N/210' message. Then run: |
|  |
|   python 02\_glossary\_tagger.py \--start\_from N |
|  |
| The script will skip windows 0 to N-1 and continue from where it stopped. |
| The checkpoint is saved in segments\_annotated.json so no progress is lost. |

# **4\.  Stage 3 — Topic and keyword tagging**

| 3 | 03\_topic\_tagger.py LLM extracts free keywords, topic labels, and filmmaking aspects. Written into every segment. \~20-40 min. |
| :---: | :---- |

## **What this stage does**

For each window, the LLM generates three things: a short topic label (3-6 words in English), a list of 3-8 free keywords, and a list of filmmaking aspect categories from a fixed set (acting, directing, cinematography, editing, sound, production, script, theory, biography).

Unlike stage 2 (which matches against a fixed glossary), stage 3 extracts open-ended terms. This allows the search to find segments based on concepts not covered by the Bordwell-Thompson glossary, such as specific names like 'Stanislavski' or specific situations like 'filming in rain'.

## **Run the command**

| \# Claude API version: |
| :---- |
| python 03\_topic\_tagger.py |
|  |
| \# Ollama version: |
| python 03\_topic\_tagger.py \--model qwen2.5:7b |
|  |
| \# Resume if interrupted: |
| python 03\_topic\_tagger.py \--start\_from 100 |

## **Expected terminal output**

|   \[1/210\] Topic tagging 0s-44s ...  'actor career beginnings' | \['acting', 'career', 'film'\] |
| :---- |
|   \[2/210\] Topic tagging 35s-79s ...  'acting methodology schools' | \['Stanislavski', 'Meisner'\] |
|   \[3/210\] Topic tagging 70s-113s ...  'filmmaking technical aspects' | \['camera', 'technique'\] |
|   ... |
|   Checkpoint saved at window 50/210 |
|   ... |
| Step 3 done. 3599/3599 segments have a topic\_label. |

## **What gets added to segments\_annotated.json**

After both stages 2 and 3, each segment looks like this — original fields untouched, four annotation fields added:

| { |
| :---- |
|   "audio\_filepath": "wav/data/video\_reduced.wav", |
|   "text":           "Stanislavski, Meisner,", |
|   "start":          2021.0, |
|   "end":            2023.02, |
|   "duration":       2.02, |
|   "detected\_language": "en", |
|   "speakerID":     "data", |
|   "speakerNumber": "SPEAKER\_00", |
|   "words": \[ {"word":"Stanislavski,","start":2021.0,"end":2022.2,...} \], |
|  |
|   "glossary\_tags":      \["alignment", "acting method"\], |
|   "keywords":           \["Meisner", "Stanislavski", "method acting", "rehearsal"\], |
|   "topic\_label":        "acting methodology schools", |
|   "filmmaking\_aspects": \["acting", "theory"\] |
| } |

## **Validate annotation quality before continuing**

Run the validation script to check coverage and spot-check results before building the index:

| python validate\_annotations.py |
| :---- |
|  |
| \# Expected output: |
| \# glossary\_tags      :  1430 / 3599  (39.7%) |
| \# keywords           :  3599 / 3599  (100.0%) |
| \# topic\_label        :  3599 / 3599  (100.0%) |
| \# filmmaking\_aspects :  3599 / 3599  (100.0%) |
|  |
| \# Top 20 glossary terms, top 20 keywords, filmmaking aspect distribution |
| \# and 5 sample annotated segments are printed for inspection. |

*39.7% glossary coverage is correct and expected. Many segments are short transitional phrases ('Ja.', 'Hm.') that genuinely do not reference any film studies concept.*

# **5\.  Stage 4 — Build the vector index**

| 4 | 04\_build\_index.py Embed all 3,599 annotated segments and store in ChromaDB. First run downloads \~420 MB model. \~5-10 min. |
| :---: | :---- |

## **What this stage does**

This is the feature extraction step. Each annotated segment is converted into a 768-dimensional embedding vector using a multilingual sentence encoder. The vector captures the meaning of the segment — including all its annotation fields — in a form that allows similarity comparison.

### **How the embedding text is built**

Rather than embedding just the raw transcript text, all annotation fields are combined into a single rich text string before embedding. This is what makes the search powerful:

| \# Raw transcript alone (weak for search): |
| :---- |
| "Stanislavski, Meisner," |
|  |
| \# Rich text that actually gets embedded: |
| "Stanislavski, Meisner, | Film terms: alignment, acting method | |
|  Keywords: Meisner, Stanislavski, method acting, rehearsal | |
|  Topic: acting methodology schools | Aspects: acting, theory" |

A query for 'method acting' will now match this segment even though 'method acting' does not appear in the raw transcript text.

### **The embedding model**

Model: paraphrase-multilingual-mpnet-base-v2 (from sentence-transformers / HuggingFace). It handles 50+ languages including German and English in the same vector space. This means 'camera movement' and 'Kamerabewegung' end up geometrically close — both will match a query for either term.

## **Run the command**

| \# Standard run |
| :---- |
| python 04\_build\_index.py |
|  |
| \# If you get memory errors on a shared server: |
| python 04\_build\_index.py \--batch\_size 8 |
|  |
| \# With environment variable thread limits set (recommended on shared servers): |
| OMP\_NUM\_THREADS=1 MKL\_NUM\_THREADS=1 TOKENIZERS\_PARALLELISM=false \\ |
|   python 04\_build\_index.py \--batch\_size 8 |

## **Expected terminal output**

| Loading embedding model: sentence-transformers/paraphrase-multilingual-mpnet-base-v2  (device: cpu) |
| :---- |
| (First run will download \~420 MB — subsequent runs use the cache) |
| Deleted existing collection 'film\_interviews' for clean rebuild |
| Embedding 3599 segments in batches of 8... |
|   8/3599 embedded |
|   16/3599 embedded |
|   ... |
|   3599/3599 embedded |
| Index built: 3599 segments stored |
|   Location:   ./chroma\_db |
|   Collection: film\_interviews |
| Step 4 done. Vector index is ready for search. |

## **Arguments reference**

| Argument | Default / Description |
| :---- | :---- |
| \--out\_dir | output — directory with segments\_annotated.json |
| \--db\_path | ./chroma\_db — where to store the ChromaDB database |
| \--embed\_model | sentence-transformers/paraphrase-multilingual-mpnet-base-v2 |
| \--collection | film\_interviews — name of the ChromaDB collection |
| \--batch\_size | 64 — reduce to 8 if you get memory errors |

| Known error: 'cannot allocate memory for thread-local data' |
| :---- |
|  |
| This happens on shared HPC servers. Fix: |
|  |
|   OMP\_NUM\_THREADS=1 MKL\_NUM\_THREADS=1 TOKENIZERS\_PARALLELISM=false \\ |
|     python 04\_build\_index.py \--batch\_size 8 |
|  |
| Or add those exports permanently to your \~/.bashrc (see Section 1.7). |

| Warning you can safely ignore |
| :---- |
|  |
|   Key: embeddings.position\_ids | Status: UNEXPECTED |
|  |
| This appears when loading the embedding model. It means the model weights have |
| a field the current sentence-transformers version does not expect. |
| It does NOT affect embedding quality. You can ignore it completely. |

# **6\.  Stage 5 — Semantic search**

| 5 | 05\_search.py  /  search.py Embed user query and retrieve most similar segments by cosine similarity. No LLM call. Sub-second response. |
| :---: | :---- |

## **What this stage does**

The user's query is passed through the same embedding model used in stage 4, producing a 768-dimensional query vector. ChromaDB computes the cosine similarity between this vector and all 3,599 stored segment vectors and returns the top-k most similar segments with their metadata and scores.

No LLM is involved in this step — it is pure vector arithmetic. This is why search is nearly instantaneous even over thousands of segments.

## **Run a search**

| \# Basic search |
| :---- |
| python 05\_search.py "camera position" |
|  |
| \# More results |
| python 05\_search.py "acting method Stanislavski" \--top\_k 10 |
|  |
| \# Filter by filmmaking aspect |
| python 05\_search.py "lighting" \--aspect cinematography |
|  |
| \# Filter by a specific glossary term |
| python 05\_search.py "memory" \--term "memory" |
|  |
| \# Search in German |
| python 05\_search.py "Kamerabewegung" |
|  |
| \# Combine filters |
| python 05\_search.py "technique" \--aspect acting \--term alignment |

## **Example search output**

| Query: 'camera position' |
| :---- |
| \====================================================================== |
|  |
| \#1  \[02:29:38 \-\> 02:29:41\]  score=0.5053  speaker=SPEAKER\_00 |
|    Topic:   non-professional actors camera behavior |
|    Terms:   — |
|    Keys:    behavior, camera, filmed, movement, non-professional |
|    Text:    Es war nicht mehr moeglich, sich zu bewegen. |
|  |
| \#2  \[57:23 \-\> 57:25\]  score=0.5039  speaker=SPEAKER\_00 |
|    Topic:   Actor-camera relationship and filmmaking tools |
|    Terms:   crane shot, tracking shot |
|    Keys:    camera, crane, dolly, extension of body, flipbook |
|    Text:    Am Set, |
|  |
| \#3  \[57:43 \-\> 57:45\]  score=0.5018  speaker=SPEAKER\_00 |
|    Topic:   Actor-camera relationship and filmmaking tools |
|    Terms:   crane shot, tracking shot |
|    Keys:    camera, crane, dolly, extension of body, flipbook |
|    Text:    also es wird eine Extension of my body in dem Moment, |

## **Understanding the score**

| Score range | Meaning |
| :---- | :---- |
| 0.70 – 1.00 | Strong match — segment is directly about the query topic |
| 0.50 – 0.70 | Good match — segment is related, may use different vocabulary |
| 0.30 – 0.50 | Partial match — shares themes but may be tangential |
| Below 0.30 | Weak match — probably not relevant |

## **Arguments reference**

| Argument | Default / Description |
| :---- | :---- |
| query | (positional) — the search terms, in quotes |
| \--top\_k | 5 — number of results to return |
| \--aspect | None — filter by filmmaking aspect (acting, cinematography, editing, etc.) |
| \--term | None — filter by a specific Bordwell-Thompson glossary term |
| \--db\_path | ./chroma\_db — path to the ChromaDB database directory |

# **7\.  Stage 6 — Conversational RAG chat**

| 6 | 06\_rag\_chat.py Multi-turn conversation. Each question triggers a search, retrieved segments sent to LLM, answer cites timestamps. |
| :---: | :---- |

## **What this stage does**

This combines stages 5 and LLM generation into a conversational interface. Every question you type triggers an automatic search (retrieving the top-5 most relevant segments). Those segments are then sent as context to the LLM, which reads them and generates a scholarly answer that cites the exact timestamps.

The conversation is multi-turn: the LLM remembers what was discussed earlier in the session, so you can ask follow-up questions without repeating context.

## **Before running — check search.py exists**

| \# Make sure the importable module copy exists |
| :---- |
| ls search.py |
|  |
| \# If it does not exist, create it: |
| cp 05\_search.py search.py |

## **Run the chat**

| \# Claude API version: |
| :---- |
| PYTHONPATH=. python 06\_rag\_chat.py |
|  |
| \# With thread limiting (recommended on shared servers): |
| OMP\_NUM\_THREADS=1 MKL\_NUM\_THREADS=1 TOKENIZERS\_PARALLELISM=false \\ |
|   PYTHONPATH=. python 06\_rag\_chat.py |
|  |
| \# Ollama version: |
| OMP\_NUM\_THREADS=1 MKL\_NUM\_THREADS=1 TOKENIZERS\_PARALLELISM=false \\ |
|   PYTHONPATH=. python 06\_rag\_chat.py \--model qwen2.5:7b |
|  |
| \# With more retrieved segments per question: |
| PYTHONPATH=. python 06\_rag\_chat.py \--top\_k 8 |

## **Example conversation**

| Film Interview RAG Chat |
| :---- |
| Type your question and press Enter. Type 'quit' to exit. |
|  |
| You: What does the speaker say about the camera as an extension of the body? |
|  |
| Assistant: Based on the retrieved segments, the speaker makes a significant |
|            statement at \[57:43-57:45\], saying 'also es wird eine Extension of |
|            my body in dem Moment' — the camera becomes an extension of the body |
|            in that moment. This is discussed in the context of crane shots and |
|            tracking shots, suggesting the speaker views technical camera tools |
|            as intimately connected to physical performance... |
|  |
| You: When is Stanislavski mentioned? |
|  |
| Assistant: Stanislavski is mentioned at \[33:41-33:43\] where the speaker says |
|            'Stanislavski, Meisner,' — placing both names together in a discussion |
|            tagged with 'acting method' and 'alignment'. The context indicates... |
|  |
| You: exit |
| Goodbye. |

## **Arguments reference**

| Argument | Default / Description |
| :---- | :---- |
| \--model | qwen2.5:7b — Ollama model (Ollama version only) |
| \--top\_k | 5 — number of segments retrieved per question |
| \--db\_path | ./chroma\_db — path to the ChromaDB database |

| Known error: ModuleNotFoundError: No module named 'search' |
| :---- |
|  |
| Cause: Python cannot import 05\_search.py because the name starts with a number. |
| Fix: |
|  |
|   cp 05\_search.py search.py |
|   PYTHONPATH=. python 06\_rag\_chat.py |
|  |
| PYTHONPATH=. tells Python to look in the current directory for modules. |

# **8\.  Full command reference — run in this order**

## **One-time setup (do once per machine)**

| conda create \-n film-rag python=3.11 \-y |
| :---- |
| conda activate film-rag |
| pip install \-r requirements.txt |
| cp 05\_search.py search.py |
|  |
| \# Add to \~/.bashrc (shared servers): |
| export CUDA\_VISIBLE\_DEVICES="" |
| export OMP\_NUM\_THREADS=1 |
| export MKL\_NUM\_THREADS=1 |
| export OPENBLAS\_NUM\_THREADS=1 |
| export TOKENIZERS\_PARALLELISM=false |
|  |
| \# Claude API version only: |
| export ANTHROPIC\_API\_KEY='sk-ant-...' |
|  |
| \# Ollama version only: |
| ollama pull qwen2.5:7b |
| \# (run 'ollama serve' in a separate terminal before using pipeline) |

## **Every time you process a new video**

| conda activate film-rag |
| :---- |
| cd /path/to/film\_rag\_pipeline |
|  |
| \# Stage 1 — parse data (\~5 seconds) |
| python 01\_prepare\_data.py |
|  |
| \# Stage 2 — glossary tagging (\~20-40 min) |
| python 02\_glossary\_tagger.py |
|  |
| \# Stage 3 — topic tagging (\~20-40 min) |
| python 03\_topic\_tagger.py |
|  |
| \# Check annotation quality (optional but recommended) |
| python validate\_annotations.py |
|  |
| \# Stage 4 — build vector index (\~5-10 min, CPU) |
| python 04\_build\_index.py \--batch\_size 8 |

## **Every time you want to search**

| conda activate film-rag |
| :---- |
| cd /path/to/film\_rag\_pipeline |
|  |
| \# Quick search |
| python 05\_search.py "your query here" |
| python 05\_search.py "acting method" \--top\_k 10 |
| python 05\_search.py "lighting" \--aspect cinematography |
|  |
| \# Conversational chat |
| OMP\_NUM\_THREADS=1 MKL\_NUM\_THREADS=1 TOKENIZERS\_PARALLELISM=false \\ |
|   PYTHONPATH=. python 06\_rag\_chat.py |

# **9\.  Troubleshooting — all known errors**

## **Errors during setup**

| Error message | Fix |
| :---- | :---- |
| conda: command not found | Miniconda is not installed or not on PATH. Run: source \~/.bashrc or restart terminal. |
| pip install fails with permission error | You are not in the conda environment. Run: conda activate film-rag |
| No module named anthropic | pip install anthropic  (inside film-rag environment) |
| No module named chromadb | pip install chromadb   (inside film-rag environment) |

## **Errors during stages 1-3 (data preparation and tagging)**

| Error message | Fix |
| :---- | :---- |
| FileNotFoundError: data.json | Run the command from inside the pipeline folder: cd /path/to/film\_rag\_pipeline |
| FileNotFoundError: Glossary\_BordwellThompson.xlsx | Make sure both input files are in the current directory |
| AuthenticationError (Claude API) | Check ANTHROPIC\_API\_KEY is set: echo $ANTHROPIC\_API\_KEY |
| RateLimitError (Claude API) | Add rate limiting: python 02\_glossary\_tagger.py \--sleep 1.0 |
| Ollama server not running | Run ollama serve in a separate terminal |
| Model qwen2.5:7b not found (Ollama) | Run: ollama pull qwen2.5:7b |
| Job interrupted mid-way | Resume with: python 02\_glossary\_tagger.py \--start\_from N  (N \= last checkpoint) |

## **Errors during stage 4 (build index)**

| Error message | Fix |
| :---- | :---- |
| CUDA initialization: NVIDIA driver too old | Already handled — the script forces CPU. The warning appears but does not cause failure. |
| cannot allocate memory for thread-local data | OMP\_NUM\_THREADS=1 MKL\_NUM\_THREADS=1 python 04\_build\_index.py \--batch\_size 8 |
| embeddings.position\_ids UNEXPECTED (warning) | Safe to ignore. Does not affect embedding quality. |
| chromadb.errors.InvalidCollectionException | pip install \--upgrade chromadb  then re-run stage 4 |

## **Errors during stage 5-6 (search and chat)**

| Error message | Fix |
| :---- | :---- |
| ModuleNotFoundError: No module named 'search' | cp 05\_search.py search.py  then  PYTHONPATH=. python 06\_rag\_chat.py |
| Collection 'film\_interviews' does not exist | Stage 4 has not been run yet, or chroma\_db/ was deleted. Re-run stage 4\. |
| Search returns 0 results | Check that stages 1-4 completed successfully and chroma\_db/ exists. |
| Low scores (all below 0.3) | Try broader query terms. The concept may not be discussed in this interview. |
| Ollama timeout during chat | Normal for large models on CPU. Increase timeout or use a smaller model. |

## **Timestamp questions**

| Question | Answer |
| :---- | :---- |
| Are timestamps accurate? | Yes. They come directly from WhisperX forced alignment and are never modified by this pipeline. |
| What if the video was re-encoded? | If the MP4 was trimmed or re-encoded after WhisperX ran, timestamps will be wrong. Always use the original file. |
| Why does the search timestamp seem off? | Segments are 2-5 seconds long. The timestamp is where that specific phrase starts, not the full topic. The full discussion may span multiple consecutive segments. |
| Can I get the ELAN annotation format too? | Yes — json\_to\_eaf.py in the original DAVA pipeline converts data.json to ELAN format. This can be run on segments\_annotated.json too. |

# **10\.  Adding more videos to the index**

The pipeline is designed for one video at a time, but ChromaDB accumulates results across runs. Once multiple videos are indexed, all search and chat commands automatically search across all of them.

## **Steps to add a second video**

| \# 1\. Place the new video's data.json in the working directory |
| :---- |
| \#    Give it a distinct name to avoid overwriting the first video's output |
|  |
| \# 2\. Run stages 1-3 for the new video |
| python 01\_prepare\_data.py \--json video2\_data.json \--out\_dir output\_video2 |
| python 02\_glossary\_tagger.py \--out\_dir output\_video2 |
| python 03\_topic\_tagger.py    \--out\_dir output\_video2 |
|  |
| \# 3\. Add to the SAME ChromaDB index |
| \#    In 04\_build\_index.py, comment out the line: |
| \#      chroma.delete\_collection(collection\_name) |
| \#    so the existing index is not wiped. Then: |
| python 04\_build\_index.py \--out\_dir output\_video2 |
|  |
| \# 4\. Search now spans both videos automatically |
| python 05\_search.py "camera movement" |
| \#    Results will show video\_id field to indicate which video each segment is from |

## **Recommended folder structure for multiple videos**

| film\_rag\_pipeline/ |
| :---- |
|   01\_prepare\_data.py |
|   02\_glossary\_tagger.py |
|   03\_topic\_tagger.py |
|   04\_build\_index.py |
|   05\_search.py |
|   search.py             (copy of 05\_search.py) |
|   06\_rag\_chat.py |
|   validate\_annotations.py |
|   Glossary\_BordwellThompson.xlsx |
|   requirements.txt |
|   chroma\_db/            (shared index — grows as you add videos) |
|   output\_interview\_01/ |
|     segments\_annotated.json |
|   output\_interview\_02/ |
|     segments\_annotated.json |
|   output\_interview\_03/ |
|     segments\_annotated.json |

