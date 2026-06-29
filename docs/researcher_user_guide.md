  
**Film Interview**

**Search System**

*User Guide for Researchers*

Find exactly what you are looking for in hours of video interviews — in seconds

| *No technical knowledge required to use this guide* |
| :---: |

# **1\.  What is this system?**

This system lets film researchers search through video interviews using plain English — just like typing into a search engine. You type a topic or concept, and the system instantly shows you the exact moments in the video where that topic is discussed, complete with a timestamp you can jump to.

Instead of watching hours of footage to find one passage, you type a short query and receive a ranked list of video moments in seconds.

| A real example from our interview data |
| :---- |
|  |
| You type:    "camera as extension of body" |
|  |
| System finds: |
|   Timestamp  57:43 \- 57:45 |
|   Spoken:    "also es wird eine Extension of my body in dem Moment" |
|   Topic:     Actor-camera relationship and filmmaking tools |
|   Terms:     crane shot, tracking shot |
|   Score:     0.50 |
|  |
| You type:    "Stanislavski method acting" |
|  |
| System finds: |
|   Timestamp  33:41 \- 33:43 |
|   Spoken:    "Stanislavski, Meisner," |
|   Topic:     Acting methodology schools |
|   Terms:     alignment, acting method |
|   Score:     0.85 |

## **What kinds of searches can I do?**

You can search in English or German. The system understands both languages at the same time, so a search for "camera movement" will also find German-language segments where someone says "Kamerabewegung".

| You want to find... | Type something like... |
| :---- | :---- |
| A film concept | "depth of field"  or  "Tiefenschärfe" |
| A named technique or person | "Stanislavski"  or  "Meisner technique" |
| A type of shot | "close-up"  or  "crane shot"  or  "tracking shot" |
| A narrative structure | "flashback"  or  "memory scene"  or  "ellipsis" |
| A topic area | "actor preparation"  or  "lighting design" |
| An emotion or working relationship | "stage fright"  or  "working with directors" |
| A German term | "Rückblende"  or  "Kamerabewegung"  or  "Regie" |

# **2\.  Two ways to use the system**

There are two modes of interaction depending on what you need.

## **Mode 1 — Quick Search**

You type a short query and receive a ranked list of matching video segments with timestamps. Best for browsing multiple results and jumping directly to specific moments.

| How Mode 1 looks |
| :---- |
|  |
| Your search:  "acting method Stanislavski" |
|  |
| Results: |
|  |
|   \#1  \[33:41 \- 33:43\]   Score: 0.85 |
|       Topic:      Acting methodology schools |
|       Film terms: alignment, acting method |
|       Spoken:     "Stanislavski, Meisner," |
|  |
|   \#2  \[34:12 \- 34:18\]   Score: 0.79 |
|       Topic:      Acting methodology schools |
|       Film terms: acting method |
|       Spoken:     "das Methodische, also von Stanislavski bis heute" |
|  |
|   \#3  \[01:28:42 \- 01:28:47\]   Score: 0.72 |
|       Topic:      Working with inexperienced performers |
|       Film terms: (none) |
|       Spoken:     "Ich finde es super spannend, mit Leuten, die weniger Erfahrung haben" |

## **Mode 2 — Conversational Chat**

You have a conversation with an AI assistant that has read all the transcripts. You ask questions in plain English and receive full narrative answers with timestamps cited. Best for complex research questions.

| How Mode 2 looks |
| :---- |
|  |
| You:         What does the speaker say about working with non-professional actors? |
|  |
| Assistant:   The speaker discusses this at \[01:28:42-01:28:47\], saying they find |
|              it exciting to work with less experienced people. A related moment |
|              appears at \[10:09-10:12\] where authenticity in performance is discussed. |
|  |
| You:         Is there a specific technique they use when directing these actors? |
|  |
| Assistant:   Based on the retrieved segments, no specific named technique is |
|              described. However at \[01:28:47-01:28:52\] they mention the importance |
|              of energy and relaxation as key principles... |
|  |
| You:         exit |
|              Goodbye. |

# **3\.  What the system knows about each segment**

Before search becomes available, a one-time preparation process runs on each video. An AI reads every passage of the transcript and adds four types of labels. These labels are what make the search powerful.

| 1 | Bordwell-Thompson film studies terms The system checks every passage against 186 standard film studies terms from the Bordwell-Thompson glossary — the leading academic reference. It tags any terms that are discussed, even if not mentioned by name. A passage describing a shot filmed from a character's eye level will be tagged with 'internal ocularization (POV)' even if the speaker never used that phrase. |
| :---: | :---- |

| 2 | Free keywords Open-ended English keywords are extracted for every passage — specific names, concepts, and topics that are mentioned. Examples: 'Stanislavski', 'crane shot', 'character development', 'stage fright'. Not limited to any fixed list. |
| :---: | :---- |

| 3 | Topic label A short English phrase (3 to 6 words) summarising what the passage is mainly about. Examples: 'Acting methodology schools', 'Actor-camera relationship and filmmaking tools', 'Career decision making in film'. This lets you understand the context of a result at a glance. |
| :---: | :---- |

| 4 | Filmmaking aspect Each passage is categorised into one or more of nine high-level areas: acting, directing, cinematography, editing, sound, production, script, theory, biography. You can use these to filter your search. |
| :---: | :---- |

## **Coverage in our sample interview (2.5-hour video, 3,599 segments)**

| What was measured | Result |
| :---- | :---- |
| Segments with Bordwell-Thompson terms | 1,430 of 3,599  (40%) |
| Segments with keywords | 3,599 of 3,599  (100%) |
| Segments with topic labels | 3,599 of 3,599  (100%) |
| Most frequent film term tagged | memory  — appeared in 198 segments |
| Second most frequent film term | suspense  — 158 segments |
| Most common keyword | collaboration  — 414 segments |
| Dominant filmmaking aspect | acting  — 2,838 segments |

| Why is glossary coverage only 40%? |
| :---- |
|  |
| Many segments are short transitional phrases: "Ja.", "Hm.", "Gut, also," or incomplete |
| sentences. These genuinely do not reference any film studies concept, so they |
| receive no glossary tag. This is expected and correct behaviour. |

# **4\.  How to read the search results**

Every result shows the same set of fields. Here is what each one means:

| VIDEO TIMESTAMP:  57:43 \- 57:45   |   Relevance score: 0.50 |
| :---- |
|  |
|   Topic:       Actor-camera relationship and filmmaking tools |
|   Film terms:  crane shot, tracking shot |
|   Spoken text: "also es wird eine Extension of my body in dem Moment" |

| Field | What it means |
| :---- | :---- |
| VIDEO TIMESTAMP | Start and end time in the video. Seek to this moment to watch it directly. |
| Relevance score | A number between 0 and 1\. Higher means more relevant. 0.5+ is a good match; 0.7+ is a strong match. |
| Topic | Short English phrase describing what this passage is mainly about, generated by AI. |
| Film terms | Bordwell-Thompson glossary terms identified in this passage. A dash means none were found. |
| Spoken text | The actual words spoken. May be in German, English, or mixed. |

## **Understanding the relevance score**

| Score range | What it means |
| :---- | :---- |
| 0.70 \- 1.00 | Strong match. The passage is directly about your topic. |
| 0.50 \- 0.70 | Good match. The passage is related, even if it uses different words. |
| 0.30 \- 0.50 | Partial match. Shares some vocabulary or themes but may be only tangential. |
| Below 0.30 | Weak match. Probably not relevant to your specific query. |

| The system understands meaning, not just keywords |
| :---- |
|  |
| If you search for "directing actors", the system will also find passages where the |
| speaker talks about "working with performers" or "guiding the cast" — because |
| it understands what the words mean, not just what letters they contain. |
|  |
| This is very different from a regular text search, which only finds passages |
| containing the exact words "directing actors". |

# **5\.  Tips for getting the best results**

## **For quick search**

### **Use specific concepts rather than single words**

| More specific (better results) | Less specific (weaker results) |
| :---- | :---- |
| "camera movement techniques" | "camera" |
| "method acting Stanislavski" | "acting" |
| "depth of field cinematography" | "focus" |
| "non-professional actors authenticity" | "actors" |

### **Use official Bordwell-Thompson terms when you know them**

The system has all 186 terms in the glossary. The official term often gives better results than a description:

| Official term to search | What it means |
| :---- | :---- |
| flashback | A scene showing earlier events |
| internal focalization | Narrative tied to one character's perspective |
| crane shot | Shot filmed from a moving crane |
| three-point lighting | Standard lighting with key, fill, and back lights |
| montage sequence | Quick edited sequence of images |
| depth of field | How much of the image is in sharp focus |
| mise-en-scene | Everything visible within the frame |
| diegetic sound | Sound that exists within the film's world |

### **Search in German too**

| German search term | English equivalent |
| :---- | :---- |
| "Kamerabewegung" | camera movement |
| "Rückblende" | flashback |
| "Schauspieler" | actor |
| "Tiefenschärfe" | depth of field |
| "Regie" | directing |
| "Beleuchtung" | lighting |

## **For conversational chat**

### **Ask complete questions**

| Good question for chat | Weaker alternative |
| :---- | :---- |
| What does the speaker say about working with first-time actors? | "first-time actors" |
| How does the interviewee describe their role preparation process? | "preparation" |
| When does the speaker mention Stanislavski and in what context? | "Stanislavski" |

### **Follow up within the same conversation**

The chat remembers what you discussed earlier. You can ask follow-up questions without repeating context:

| Example of a productive follow-up conversation |
| :---- |
|  |
| You:         What does the speaker say about lighting on set? |
| Assistant:   \[answers with timestamps about lighting\] |
|  |
| You:         Do they prefer natural or artificial light? |
|              (no need to repeat 'lighting' \- the system remembers) |
| Assistant:   \[answers based on earlier context plus a new search\] |
|  |
| You:         Are there moments where they discuss working with the |
|              cinematographer specifically on lighting decisions? |
| Assistant:   \[searches for more specific results\] |

## **General tips**

* If you get too few results, use a shorter or broader query

* If you get irrelevant results, add more specific words to your query

* Results show in English but matched passages may be in German — this is correct

* The system returns the top 5 most relevant passages by default — the technical team can increase this

* Timestamps appear as MM:SS or HH:MM:SS depending on video length

* Scores above 0.5 are worth investigating; below 0.3 are usually not relevant

# **6\.  The Bordwell-Thompson glossary**

The system uses 186 terms from David Bordwell and Kristin Thompson's Film Art: An Introduction — one of the most widely used film studies textbooks. The glossary covers all major areas of film analysis.

| Glossary area | Example terms |
| :---- | :---- |
| Narratology | flashback, ellipsis, suspense, flashforward, internal focalization, memory |
| Camera Movement | crane shot, tracking shot, pan, tilt, Steadicam, handheld |
| Composition | depth of field, close-up, wide shot, framing, rule of thirds |
| Editing | montage, cross-cutting, match on action, jump cut, continuity editing |
| Lighting | three-point lighting, key light, fill light, backlight, practical lights |
| Sound | diegetic sound, non-diegetic sound, voiceover, score, ambient sound |
| Visual Effects | compositing, matte painting, rear projection, greenscreen |
| Higher Order Semantics | mise-en-abyme, allegory, symbolism, genre conventions |

## **Ten glossary terms with plain-language definitions**

| Term | Plain language definition |
| :---- | :---- |
| flashback | A film segment showing events that occurred before the current point in the story. Often used to show a character's memories. |
| depth of field | How much of the image is in sharp focus. Shallow depth blurs the background; deep depth keeps everything sharp. |
| crane shot | A shot filmed from a camera on a crane, allowing vertical movement through the air. |
| internal focalization | The story is told from one character's perspective — we only know what they know. |
| montage sequence | A rapid series of shots edited together to compress time or create an emotional impression. |
| three-point lighting | Standard setup: key light (main), fill light (softens shadows), backlight (separates subject from background). |
| diegetic sound | Sound that exists within the film's world — dialogue, footsteps, music from a radio. Opposite of score/narration. |
| mise-en-scene | Everything visible in the frame: set design, costumes, lighting, actor positioning. |
| alignment | The connection between viewer and character, made through camera angle and narrative positioning. |
| ellipsis | Omission of time from the narrative — a cut from morning to evening implies time passed without showing it. |

# **7\.  Frequently asked questions**

**Q:  Do I need programming skills to use the search?**

No. Once set up by the technical team (a one-time process), you use it by typing into a chat interface — like a search engine or messaging app. No technical knowledge is needed.

**Q:  Can I search in German?**

Yes. The system is designed for mixed German-English interviews. You can type in English, German, or a mix. A search for 'camera movement' and 'Kamerabewegung' will return overlapping results.

**Q:  Why does the spoken text in results sometimes seem unrelated to my query?**

Segments are typically 2-5 seconds long — often incomplete sentences. The match was made because of the broader topic and tags attached to that window of speech, not just the literal words visible. Watch the full video at that timestamp for full context.

**Q:  What does a score of 0.50 mean? Is that good?**

A score of 0.50 is a moderate match. For a specific concept in a long interview, scores of 0.45-0.60 are typical and still useful. Above 0.70 is a strong match. Below 0.30 is generally not worth investigating.

**Q:  The result is in German and I do not read German. What should I do?**

Paste the German text into DeepL or Google Translate. The topic label and film terms in the result are always in English, so you can often understand the context from those fields alone.

**Q:  Can I search for a specific speaker?**

The current system does not filter by speaker name. Each result shows a speaker ID (SPEAKER\_00, SPEAKER\_01, etc.) corresponding to a specific person. Mention this to the technical team if speaker filtering would help your research.

**Q:  How many results does each search return?**

Five by default. The technical team can increase this — for example to 10 or 20 results for a broader research sweep.

**Q:  Can the system search across multiple videos at once?**

Yes. Once multiple videos have been processed, all searches automatically cover all of them. Each result shows which video it comes from so you can locate the correct file.

**Q:  How accurate is the AI tagging?**

Very good for well-defined film studies concepts. The Bordwell-Thompson terms are tagged with high accuracy. Free keywords and topic labels are accurate but may occasionally be too broad. The system is a research aid — reviewing the actual video segment remains important.

**Q:  What languages does the system support?**

German and English, which covers this interview collection. The embedding model supports 50+ languages, so interviews in French, Italian, Spanish, or other languages could be added without changes.

# **8\.  Glossary of system terms**

Technical terms used in this guide and in the search interface, explained in plain language.

| Term | Plain language explanation |
| :---- | :---- |
| Segment | A short piece of speech (usually 2-5 seconds) from the transcript. The system searches at the level of individual segments. |
| Timestamp | The time position in the video where a segment appears, shown as MM:SS or HH:MM:SS. |
| Embedding | A mathematical way of representing the meaning of text. Two texts with similar meaning have similar number representations — this is how the system finds relevant segments even when exact words differ. |
| Vector database | The database storing all segment embeddings. It finds the most similar segments to a query in milliseconds. |
| RAG | Retrieval-Augmented Generation — the technical name for this type of system. It retrieves relevant segments (Retrieval) then uses AI to generate a readable answer (Generation) citing timestamps. |
| Annotation | Adding labels (glossary tags, keywords, topic labels) to each segment. Done automatically by AI before search becomes available. |
| Relevance score | A number between 0 and 1 indicating how closely a segment matches your query. |
| Bordwell-Thompson | The film studies term list from Film Art: An Introduction by David Bordwell and Kristin Thompson. 186 terms covering all major areas of film analysis. |
| Filmmaking aspect | One of nine high-level categories: acting, directing, cinematography, editing, sound, production, script, theory, biography. |
| Claude (Anthropic) | The AI used for annotation and conversational chat. It reads retrieved transcript segments and generates answers citing timestamps. |

# **9\.  Quick reference — print and keep**

| How to search — 4 key principles |
| :---- |
|  |
| 1\.  Be specific.  Use 3-5 words rather than 1\. |
|     Good: "method acting preparation rehearsal"     Weak: "acting" |
|  |
| 2\.  Use film terms.  The system knows all 186 Bordwell-Thompson terms. |
|     Good: "internal focalization"  or  "montage sequence" |
|  |
| 3\.  Try German.  The system is fully bilingual. |
|     Good: "Kamerabewegung"  or  "Rückblende"  or  "Schauspieler" |
|  |
| 4\.  For complex questions, use the chat.  Type a full question. |
|     Good: "What does the speaker say about working with non-professional actors?" |

| How to read a result |
| :---- |
|  |
|   Timestamp   \[57:43 \- 57:45\]       Seek to this point in the video |
|   Score       0.50                  Relevance (0.7+ strong, 0.5+ good, 0.3- weak) |
|   Topic       'Actor-camera...'     What this passage is mainly about |
|   Film terms  crane shot            Bordwell-Thompson terms identified |
|   Spoken      "also es wird..."     The actual words (may be German) |

| Useful film terms to search |
| :---- |
|  |
|   Narrative:  flashback  |  ellipsis  |  suspense  |  flashforward  |  memory |
|   Camera:     crane shot  |  tracking shot  |  close-up  |  pan  |  tilt |
|   Lighting:   three-point lighting  |  key light  |  natural light  |  fill light |
|   Editing:    montage sequence  |  match on action  |  cross-cutting  |  jump cut |
|   Framing:    depth of field  |  composition  |  mise-en-scene  |  framing |
|   Story:      internal focalization  |  alignment  |  allegiance  |  ellipsis |
|   Sound:      diegetic sound  |  voiceover  |  score  |  ambient sound |

| If results seem wrong |
| :---- |
|  |
|   Too few results?      Use a shorter or broader query |
|   Irrelevant results?   Add more specific words to your query |
|   All in German?        Normal — translate with DeepL or Google Translate |
|   Score too low?        The concept may not have been discussed in this video |
|   Need more results?    Ask the technical team to increase the result count |

