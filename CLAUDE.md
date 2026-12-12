# vector_databases-tutorial — Vector Databases

Public student repo of the vector-databases course of the GenAI engineering path on Skillmea
(registry slug `vector-databases`, mapping key `vector-databases`). Syncs to the Courses drive
folder `4. Vector Databases (SYNCED)/course_materials (shared)` via `drive-push` (root files:
`requirements.txt`, `0_vector_databases_intro.pptx`, `README.md`; the five module folders).
Reworked 2026-11-22 before filming (target about 3 hours of video). Enterprise customers also
run these notebooks, always in Colab, sometimes all on keys Robert hands out.

## Heading contract (since 2026-11-22): the notebooks follow the videos

Same contract as `MCP-tutorial`. Robert films only what stays stable (concepts); the very
technical parts are not filmed.

- `## K.V Title` = exactly one video = lecture code `K_V` in the Skillmea tab "Vector Databases"
  (23 lectures: 0_1, 0_2, 1_1 to 1_7, 2_1 to 2_4, 3_1, 3_2, 4_1 to 4_4, 5_1 to 5_3, 6_1).
  Chapter K = module folder K; the seven videos of chapter 1 run across its three notebooks.
  1.2 "How the search stays fast: the index" was added on 2026-11-22 at Robert's request
  (`add_index_section_2026_11_22.py`): pure numpy, no Chroma, the same walk as the slide in the
  intro deck (26 steps, 126 comparisons of 2,000; the slide builder asserts these numbers).
- `###` = sub-parts and rituals inside a video.
- `## 🛠️ Developer corner: …` = no video, collapsed in Colab (`metadata.colab.collapsed_sections`
  lists the `metadata.id` of the corner heading cells). Tasks inside corners are `**🛠️ Stretch.**`.
- Unnumbered and not videos: `## Setup…`, `## Opening the store`, `## Cleaning up`,
  `## What you take with you`.
- **Two invariants**, tested by `training-ops/filming/vector-databases/build/skip_safety.py`
  (executes a corner-stripped copy of every notebook outside the repo): a corner never defines
  anything the numbered path uses, and Run all works with and without corners.
- Renaming, adding or moving a numbered section means updating the Skillmea tab and the chapter
  table in the README in the same go. When a concept moves, it moves to a corner, never out of
  the notebook. Cross-references use section numbers ("section 2.2") or plain words, never the
  old per-notebook numbers.

## Layout (all notebooks committed executed, with outputs)

| Folder | Notebooks | Built by |
|---|---|---|
| `1. ChromaDB` | embeddings, semantic search + RAG, chunking and overlap | 2026-09 builders are gone; the .ipynb is the source (one-off scripts: `restructure_2026_11_22.py`, for notebook 3 `rework_chunking_nb_2026_12_11.py` and `rework_chunking_nb_2026_12_12.py`) |
| `2. Pinecone` | `1_Managed_Vector_Database_Pinecone.ipynb` + `articles_400.csv` | `build_pinecone_nb.py`, `make_articles_400.py` |
| `3. LlamaIndex` | `1_LlamaIndex_RAG_and_Document_Parsing.ipynb` + `livestock_poultry.pdf` + `livestock_poultry_parsed.md` | `build_llamaindex_nb.py`, `make_parsed_fallback.py` |
| `4. Graph_Databases` | graph fundamentals with Neo4j, `2_graphrag_neo4j.ipynb` | the .ipynb is the source (one-off scripts, last: `rework_graph_nb1_2026_12_12.py`, `rework_graph_nb2_2026_12_12.py`) |
| `5. Securing_RAG` | `1_Securing_RAG.ipynb` + `support_tickets_raw.jsonl` | `build_security_nb.py` |

Builders live in `training-ops/filming/vector-databases/build/` (never in this repo; `nbkit.py`
holds the shared key cell). **Change a built notebook in its builder, rebuild, re-execute.** A
hand edit of the .ipynb is lost at the next build. Lecture notes and the filming plan:
`training-ops/filming/vector-databases/`.

## Chunking notebook (`1. ChromaDB/3_Chunking_and_Overlap_with_ChromaDB.ipynb`, reworked 2026-12-11 and 12-12)

A reading of sections 1.6 and 1.7 before a live run showed that the experiments could be taken the
wrong way round ("distance 0 after 200 words" as "200 words are enough"), so the pictures and the
prose were rebuilt (the headings and the storyline stayed; the videos of 1.6 and
1.7 show the older pictures and say the same things).

- **Never write "the vector of the full text".** The vector Chroma keeps for an article is the vector
  of its first 254 word pieces. The experiment compares against "the vector in the store"
  (`stored_vector`, read from `cyber_docs`).
- **Two units of length, both named in the text** (never "rulers": the word made no sense in Slovak): word pieces (the embedding model's tokens; the ceiling of
  256 is counted in them, 254 after the start and end markers) and `tiktoken` tokens (chunk sizes).
  `count_pieces()` and `read_part()` use the model's own tokenizer file from Chroma's model cache
  (`embedding_functions.ONNXMiniLM_L6_V2.DOWNLOAD_PATH`, an internal of chromadb 1.5.9: check it when
  the pin moves). A 256-token chunk is longer than 256 word pieces; the picture hatches what falls off.
- **One colour per article in every picture** (`COLORS`, defined in the first picture cell).
- **The yardstick of 1.7 is three marks for the top result:** `whole` / `cut` / `miss` (`mark()`,
  `MARKS`). The labels are printed in pictures, so translations keep them in English with a gloss.
- Numbers the prose quotes (re-read them after every re-execution): 194 of 432 words read; 575 word
  pieces against 538 tokens; longest chunk 115 word pieces; filled 0.18 / hollow 0.38; document level
  0.858, chunk 0.696, "no ceiling" 0.863 and place 3; 11 of 12 and 12 of 12; means 0.63 against 0.46;
  marks at 32 tokens 6 miss, 5 cut, 1 whole; the post-quantum question misses at every size because
  token 512 of that article falls inside the word "post-quantum".
- **Second pass on 2026-12-12** (Robert's and Janka's reading of the Slovak edition; 71 cells): the
  concept picture under "Why is there a ceiling at all?" (`img/why_ceiling_*.png`), "Would a model that
  reads everything fix it?" as its own part with three bars, the part "How to test a search: a question,
  the right document, a gold phrase", the twelve-question cell split into test set, measurement and
  picture (four bars first, the picture per question as detail), the three panels of 1.7 redrawn as
  bars with a sentence on what cost means (tokens of the three best chunks), the two overlap heatmaps
  replaced by two bar charts in two cells. A cell that only draws starts with `# Picture only:`.
- Translations are keyed by cell number, so a change that inserts or removes cells needs a remap of the
  `tr/` files: `training-ops/translations/remap_tr.py` (see the translations README).

## Levers notebook (`1. ChromaDB/4_Making_Retrieval_Better.ipynb`, since 2026-12-05)

Eight levers measured on the Hanatek knowledge base of the challenge: multilingual embedding model,
chunks with title, BM25 keyword search (plain Python, crude Czech stemmer), rank fusion + codes
first, status filter, cross-encoder reranker (`mmarco-mMiniLMv2-L12-H384-v1`), question rewriting,
a model that may say "nothing answers this". Two developer corners (Chroma's own `where_document`
and cloud-only `search()`; a local e5 model, switched off).

- **Not filmed, so no numbered sections** and no row in the Skillmea tab. If Robert films it, it
  gets numbers then (1.8 onward) with the usual tab + README update.
- Built by `training-ops/filming/vector-databases/build/build_levers_nb.py`; needs `OPENAI_API_KEY`.
  It reads `challenge.py`, the corpus and `questions_practice.jsonl` from `../Challenge_Retrieval`
  (downloaded from GitHub in Colab), keeps everything in memory and writes no files.
- Its numbers (7 → 17 or 18 → 21 → 23 → 23 → 26 → 29 → 30 → 36 of 36 practice questions; lever 1
  moves by one between runs because the embedding API is not bit-stable) are quoted in
  the prose in words ("one in five", "the score did not move").
- **Pictures and explanations added 2026-12-12** (the lever functions did not change; 73 cells): what the
  knowledge base holds, one card per kind of question, lever 2 with one question against the printing
  guides of twelve sites (the place of the Zlín guide without the title moves between 4 and 5 from run
  to run, so the prose says "not the closest"), lever 3 in two parts ("what is a word?" with links to
  simplemma, MorphoDiTa and the `czech` analyzer of Elasticsearch; BM25 with three ideas, links to
  rank-bm25 and bm25s, and a picture of one question word by word), lever 4 with two ranked lists and
  the merged one (place 9 by meaning, 4 by words, 3 merged), lever 6 with the concept picture
  `img/embedding_vs_reranker_*.png`, a table of strengths and weak spots, and one question before and
  after (place 11 to 1). Re-read these numbers against the output after every re-execution.
- `embed()` waits and retries on a rate limit (up to 60 times, 5 to 15 s apart) because a whole room
  on one key starts at once. Rehearsed 2026-12-05 with
  `training-ops/filming/challenges/retrieval/rehearse_15_embeddings.py`: 15 parallel runs, 16.9M
  tokens against a limit of 5M per minute, all done after 114 s, none failed (without the wait 13 of
  15 crashed). Do not remove it. After any change to the corpus,
  the practice set or a lever: re-execute, read every "What just happened?" against its output,
  and run `training-ops/filming/challenges/retrieval/check_levers_on_challenge.py` (the same
  functions must NOT reach 30 of 30 on the challenge sets; on 2026-12-05: 29 and 29; on 2026-12-12,
  with the same functions: 30 on the public set and 29 on the hidden one, so the last public point
  depends on the run. The ranking's second column, seconds per question, is what keeps a copy of
  the notebook from winning).
- Translated (CZ, SK) like the other notebooks.

## Retrieval challenge (`Challenge_Retrieval/`, since 2026-12-05)

A scored hands-on, not a lecture: no numbered sections, no video, no chapter number (chapter 6 is
taken by the closing video). Built for a live training in December 2026 as a permanent extension.

- Files: `Retrieval_Challenge.ipynb` (starter, executed, no key), `starter.py` (same as a plain
  file), `challenge.py` (loading + scorer, standard library only), `corpus.jsonl` (449 documents
  of the invented company Hanatek), `questions_public.jsonl`, `questions_hidden.enc`, `README.md`.
- **Everything except the notebook builder is generated** by
  `training-ops/filming/challenges/retrieval/` (`build_corpus.py` → `build_questions.py` →
  `qa_pool.py` → `export_challenge.py`); the notebook by
  `training-ops/filming/vector-databases/build/build_challenge_nb.py`. Never edit the data files
  by hand: a question's right document is known only through the builder. `challenge.py` IS the
  source (the exporter imports it to encrypt the hidden set).
- The hidden set's passphrase is in the builder folder (private repo), never here.
- The baseline must stay at about 5 of 30 and every lever must move the score: after any change to
  the corpus or the questions re-run the dry run (`DRY_RUN.md` in the builder folder).
- In the Drive mapping, and **translated since 2026-12-10** (Czech, Slovak): the notebook
  (`Retrieval_Challenge_CESTINA.ipynb` / `_SLOVENCINA.ipynb`) and the briefing. The translated
  `README.md` lives in `training-ops/translations/vector-databases/<lang>/files/Challenge_Retrieval/README.md`;
  `nbtr.py` treats a challenge README as a briefing (see `training-ops/translations/README.md`). A
  change to the notebook OR to this README ends with extract, re-translate, build, verify and a
  drive-push of the three keys. The scorer's table, the questions and the code stay English.
  The corner test (`[1-5]. */`) still skips this folder.
- **The note for coding agents (since 2026-12-10).** `Challenge_Retrieval/AGENTS.md` and `Challenge_Retrieval/CLAUDE.md`
  (one line, `@AGENTS.md`) are NOT maintainer notes. They talk to the coding agent of a participant:
  this is a training exercise, do not write the whole solution at once, offer to work on it together.
  The same request is one paragraph at the top of the README, at the end of the notebook's first
  prose cell and in two lines of the `starter.py` docstring. When you maintain the challenge, that
  note is not for you. Where it has to be, why, and what was measured:
  `training-ops/filming/challenges/FORMAT.md`. Drive and the language folders get `AGENTS.md` only
  (drive-push and `nbtr.py` skip every `CLAUDE.md`); that is enough there.

`0_vector_databases_intro.pptx` (7 slides, Slovak notes) is edited by Robert on Drive; pull
before pushing. `recordings/` (July 2026, gitignored) describes the OLD notebooks.

## Conventions

- Pins (tested together 2026-11-22 on Python 3.13, which is what Colab runs): `chromadb==1.5.9`,
  `pinecone==10.3.0`, `openai==3.51.0`, `llama-index-core==0.14.26` (+ `llms-openai==0.9.0`),
  `llama-cloud==2.19.0`, `neo4j==6.4.1`, `networkx==3.7` (needs Python 3.12+). The `%pip` line of
  every notebook repeats the pins from `requirements.txt`; change both together.
- Default model `gpt-6-luna` (0.10 USD per million input tokens; a reasoning model). Prices in
  prose as "0.10 USD", never "$0.10".
- **Key cell:** every notebook uses `colab_secret()` / `get_key()` from `nbkit.py` (retry loop
  for Colab's "Grant access" dialog, `.strip()`, one test request). Do not simplify it; see
  `MCP-tutorial/CLAUDE.md`, "Colab check", for why.
- **Shared-key rules (workshops):** Pinecone = one shared index `vdb-course` + a random
  namespace per student, clean-up deletes only the own namespace, never the index (free plan: 5
  indexes, 100 namespaces per index, 5M embedding tokens a month per hosted model, 500 rerank
  requests a month). LlamaParse = no names to collide, 5 parse jobs at a time on the free plan,
  parsed files cached 48 h; the notebook falls back to `livestock_poultry_parsed.md`. Verified
  2026-11-22 with five simultaneous runs of the Pinecone notebook on one key.
- Pinecone uses the Documents API (schema with `embed` + `full_text_search` on one text field;
  filter fields are NOT declared in the schema; `embed` and `text` scoring cannot be combined in
  one request, hence the client-side rank fusion).
- GraphRAG has no LlamaIndex (Pydantic + `responses.parse`, plain Chroma). Extraction is not
  deterministic: after a re-run read sections 5 and 6 against the prose.
- Securing RAG: on `gpt-6-luna` crude "ignore your instructions" injections fail even with a
  naive prompt (measured 2026-11-22), so the demo plants a false FACT (fake helpdesk number).
  Re-measure before changing the model.
- Neo4j: locally `docker run -d --name neo4j -p 7474:7474 -p 7687:7687 -e NEO4J_AUTH=neo4j/password123 neo4j:5.26-community`;
  in Colab the notebooks install tarball 5.26.30 + Java 17 (verified live in Colab 2026-11-22).
- Data files are fetched from GitHub raw inside the notebooks, so a new data file works in
  Colab only after it is pushed to `main`.
- **Concept pictures (since 2026-12-12):** a schema without data is a PNG in `img/` at the repo root,
  in three languages (`<name>_en.png`, `_cs.png`, `_sk.png`), made by
  `training-ops/filming/vector-databases/build/make_concept_pictures.py` and shown in a markdown cell
  through its raw GitHub URL (`<img src=".../main/img/<name>_en.png" alt="..." width="950">`). So a new
  picture shows only after a push. `nbtr.py` points the translated editions at `_cs` / `_sk` and
  refuses to build when one is missing. `img/` is not in the Drive mapping and does not need to be.
  Charts of measured data stay matplotlib cells with English labels.
- **Graph notebooks, reworked 2026-12-12.** Notebook 1 (60 cells): the practice part starts with an
  empty database, the picture `img/cypher_drawing_*.png`, "Cypher, one step at a time" (CREATE, the two
  stored lists, MATCH and RETURN, filter, relationship, direction, all in one), in 4.2 a picture of the
  shape of the company graph drawn from the database, one employee with everything attached, `count()`
  and `collect()` each on a one-hop query. Notebook 2 (56 cells): the picture `img/three_ways_*.png`,
  "Path (b) had it easy" (entity linking, a full-text index over node names, `find_nodes()`), "Before
  (c): what our GraphRAG is, and what it is not", (c) step by step and then as `graphrag()`, and a
  router with a two-field schema (`Route`, `route()`) that sends a question to the graph or to the
  vector search.
- Classroom voice rules: `ADK-tutorial/CLAUDE.md`.

## Refresh outputs

Keys: `~/.config/training-ops/vector_databases.env` (`OPENAI_API_KEY`, `PINECONE_API_KEY`,
`LLAMA_CLOUD_API_KEY`, EU region). `.venv` is Python 3.13 with `requirements.txt` plus `pip`.

```
set -a; . ~/.config/training-ops/vector_databases.env; set +a
.venv/bin/jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=1800 "<folder>/<notebook>.ipynb"
```

Module 4 needs the Neo4j container running. After executing: read every output against its
prose, grep the .ipynb for local paths and keys, delete the `chroma_db/` folders the notebooks
create (`1. ChromaDB/`, `3. LlamaIndex/`; drive-push syncs the working tree), then
`drive-push --status`, dry-run, `--apply` after Robert confirms, and list the Drive folder.

## Open (as of 2026-11-22)

See `training-ops/filming/vector-databases/FILMING_PLAN_2026-11.md`, section "Still open".

## Translations (Czech, Slovak) and the Drive language folders

Since 2026-12-03 the shared Drive folder `4. Vector Databases (SYNCED)/course_materials (shared)` holds three
language folders, each with the usual course structure: `EN - English` (this repo, mapping key
`vector-databases`), `CZ - Čeština` (`translations/cs/`, key `vector-databases-cs`) and `SK - Slovenčina`
(`translations/sk/`, key `vector-databases-sk`). Wherever this file names the Drive folder of the course,
the English files now sit one level deeper, in `EN - English`.

- **`translations/<lang>/` is GENERATED. Never edit it by hand.** The translated text lives in
  `training-ops/translations/vector-databases/<lang>/tr/`; `training-ops/translations/nbtr.py build vector-databases <lang>`
  rebuilds the whole folder (translated notebooks `*_CESTINA.ipynb` / `*_SLOVENCINA.ipynb` with
  their own Colab badge, plus copies of everything else the course ships).
- Only markdown cells and `#` comments are translated; code, names, prompts, outputs and cell
  metadata (collapsed sections included) are identical to the English notebook. The builder
  rejects anything else.
- **A change to an English notebook is not finished until both translations are refreshed**,
  a plain re-execution included: `nbtr.py extract vector-databases`, re-translate the changed blocks in
  both `tr/` folders, `build` and `verify` for `cs` and `sk`, commit and push this repo, then
  drive-push the three keys. `nbtr.py status` shows what is behind; `/wrap-up` runs it.
  Full recipe: `training-ops/translations/README.md`.
- Tools that walk the repo for notebooks (executors, linters, corner-strip tests) must skip
  `translations/`.
