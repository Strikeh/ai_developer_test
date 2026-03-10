# RAG Documentation Assistant

A Retrieval-Augmented Generation system that answers questions grounded in internal documentation for a fictional construction software platform.

## Features

- **Hybrid search**: combines semantic (vector) search with BM25 keyword search for better retrieval
- **Authority-aware ranking**: official docs outrank internal notes, which outrank archived specs
- **Metadata inference**: automatically classifies documents by analysing filenames and content disclaimers
- **Anti-hallucination guards**: refuses to answer when retrieval confidence is too low
- **Conflict-aware prompting**: instructs the LLM to prefer current/official sources and flag contradictions
- **Source citations**: every answer includes the filenames used to generate it
- **Evaluation framework**: reproducible test set with automated pass/fail checking

## Architecture

```
Question
   │
   ▼
┌──────────────────────┐
│  Query Preprocessing │
└──────────┬───────────┘
           │
     ┌─────┴─────┐
     ▼           ▼
┌─────────┐  ┌───────┐
│ Semantic │  │ BM25  │
│  Search  │  │Search │
└────┬─────┘  └──┬────┘
     │           │
     └─────┬─────┘
           ▼
┌──────────────────────┐
│   Hybrid Merge +     │
│  Authority Weighting │
│  + Score Penalties   │
└──────────┬───────────┘
           ▼
┌──────────────────────┐
│   Heuristic Reranker │
└──────────┬───────────┘
           ▼
┌──────────────────────┐
│   Retrieval Guard    │
│ (confidence check)   │
└──────────┬───────────┘
           ▼
┌──────────────────────┐
│  Context Builder     │
│ (dedup + format)     │
└──────────┬───────────┘
           ▼
┌──────────────────────┐
│  LLM Generation      │
│ (grounded prompting) │
└──────────┬───────────┘
           ▼
┌──────────────────────┐
│  Post-gen Validation │
│ + Citation Extraction│
└──────────┬───────────┘
           ▼
      AnswerResponse
   {answer, sources, notes}
```

## Web Interface

### Ask Page
![Ask Page](assets/images/ask.png)

### Documents & Indexing
![Documents](assets/images/docs.png)

### Question History
![History](assets/images/history.png)

### Settings
![Settings](assets/images/settings.png)

## CLI Interface
![CLI](assets/images/cli.png)

### Key Design Decisions

| Decision | Rationale |
|---|---|
| **Hybrid search (vector + BM25)** | Semantic search understands meaning but can miss exact terms like `INVOICING_COMPLETED`. BM25 catches these. Together they cover more ground. |
| **Authority-based metadata inference** | The dataset mixes official docs, internal notes, slack dumps, and archived specs. Without authority weighting, outdated info could dominate answers. |
| **Filename + content heuristics** | Documents aren't labelled – we infer quality from naming patterns (`archived_*`, `*_slack_*`) and content disclaimers ("Do not treat this as official specification"). |
| **Scoring formula** | `final_score = 0.55 × semantic + 0.25 × keyword + 0.20 × authority`, with penalties for archived (−0.15), internal (−0.10), and disclaimer (−0.10) sources. |
| **Structure-aware chunking** | Splits on markdown headings first, then merges tiny sections and splits large ones with overlap. Preserves context better than naive character splitting. |
| **Retrieval confidence guard** | If the best chunk scores below 0.30, the system refuses to answer rather than hallucinate. |
| **Conflict-aware system prompt** | The LLM is explicitly told to prefer official/current docs and flag when sources contradict each other. |
| **ChromaDB** | Simple, local, no infrastructure needed. Perfect for this exercise. |
| **OpenAI models** | `text-embedding-3-small` for embeddings, `gpt-4o-mini` for generation. Fast, cheap, high quality. Easily swappable. |

## Quick Start

### Prerequisites

- Python 3.11+
- An OpenAI API key

### Installation

```bash
cd rag_assistant
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

### Index the documents

```bash
python scripts/ingest.py
# Or specify a custom docs folder:
python scripts/ingest.py --docs-dir /path/to/docs
```

### Ask a question (eenvoudige script-interface)

```bash
python scripts/ask.py "Can invoices exist on blocks?"
python scripts/ask.py "Who can approve supplier proposals?"
```

### Start de API server

```bash
python -m uvicorn app.main:app --reload --port 8000
```

> **Windows-opmerking:** gebruik altijd `python -m uvicorn` in plaats van `uvicorn` direct. Op Windows (zeker met de Store-versie van Python) staat de scripts-map vaak niet in het PATH, waardoor `uvicorn` als commando niet herkend wordt.

query via curl:
```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What are addendums used for?"}'
```

### Start de webinterface

> De API server moet draaien voordat je de frontend opstart.

```bash
# Terminal 1 — backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload

# Terminal 2 — frontend (navigeer expliciet naar de frontend-submap)
cd rag_assistant/frontend
npm install      # eenmalig
npm run dev
```

> **Belangrijk:** voer `npm install` en `npm run dev` altijd uit vanuit de `rag_assistant/frontend/` map, niet vanuit `rag_assistant/` zelf. Anders kan de module resolution voor Tailwind CSS mislopen.

Open daarna [http://localhost:3000](http://localhost:3000) in de browser.

### Run evaluation

```bash
python scripts/evaluate.py
# Of via de CLI (zie CLI-sectie hieronder):
python scripts/cli.py evaluate --verbose
```

### Run tests

```bash
pytest tests/ -v
```

---

## CLI Referentie

De CLI (`scripts/cli.py`) biedt een volledige terminal-interface die direct de Python-modules aanroept — zonder dat de API-server hoeft te draaien.

```bash
# Basisgebruik
python scripts/cli.py --help
python scripts/cli.py <commando> --help
```

### `ask` — Stel een vraag

```bash
python scripts/cli.py ask "Wat zijn de facturatieregels?"
python scripts/cli.py ask "Wie kan leveranciers goedkeuren?" --no-save
python scripts/cli.py ask "Wat zijn addendums?" --json
```

| Optie | Standaard | Beschrijving |
|---|---|---|
| `--save` / `--no-save` | `--save` | Sla de vraag op in de geschiedenis |
| `--json` | uit | Geef ruwe JSON-output in plaats van rich-panelen |

De output toont het antwoord in een opgemaakt paneel, de gebruikte bronnen, notities (bijv. tegenstrijdige bronnen), en een vertrouwensindicator (Sterk / Gedeeltelijk / Laag).

---

### `ingest` — Indexeer documenten

```bash
python scripts/cli.py ingest
python scripts/cli.py ingest --docs-dir /pad/naar/docs
```

| Optie | Beschrijving |
|---|---|
| `--docs-dir PATH` | Kopieer documenten vanuit deze map naar `data/raw_docs` en indexeer ze |

Voert de volledige pipeline uit: laden → chunken → embedden → opslaan in ChromaDB + BM25.

---

### `rebuild` — Herbouw de volledige index

```bash
python scripts/cli.py rebuild
python scripts/cli.py rebuild --yes   # sla bevestiging over
```

Verwijdert de bestaande ChromaDB- en BM25-index volledig en herindexeert alle documenten in `data/raw_docs`. Handig na grote wijzigingen in de documentenset.

---

### `status` — Toon systeemstatus

```bash
python scripts/cli.py status
```

Geeft een overzichtstabel met:
- ChromaDB- en BM25-beschikbaarheid
- Aantal geïndexeerde documenten en chunks
- Aantal brondocumenten in `data/raw_docs`
- Gebruikte embedding- en chatmodellen
- Retrieval-instellingen (Top-K waarden)
- Chunksverdeling per documentgroep (official / historical / internal / archived)

---

### `docs` — Toon geïndexeerde documenten

```bash
python scripts/cli.py docs
python scripts/cli.py docs --group official
python scripts/cli.py docs --limit 10
```

| Optie | Beschrijving |
|---|---|
| `--group TEXT` | Filter op groep: `official`, `historical`, `internal`, `archived` |
| `--limit N` | Maximum aantal rijen (standaard: 50) |

Toont per document: bestandsnaam, groep, type, autoriteitsscore (bijv. *Zeer hoog – 90%*) en archiveringsstatus.

---

### `history` — Beheer vraaggeschiedenis

De `history`-subgroep heeft vier commando's:

#### `history list`

```bash
python scripts/cli.py history list
python scripts/cli.py history list --search "factuur" --limit 10
python scripts/cli.py history list --pinned
```

| Optie | Beschrijving |
|---|---|
| `--search TEXT` | Filter op vraagtekst |
| `--pinned` | Toon alleen vastgepinde vragen |
| `--limit N` | Maximum aantal resultaten (standaard: 20) |

#### `history show`

```bash
python scripts/cli.py history show 08dfa6ff
```

Toont het volledige antwoord, bronnen, notities en vertrouwensniveau voor de opgegeven vraag. Korte ID-prefixen worden automatisch herkend.

#### `history pin` / `--unpin`

```bash
python scripts/cli.py history pin 08dfa6ff
python scripts/cli.py history pin 08dfa6ff --unpin
```

#### `history delete`

```bash
python scripts/cli.py history delete 08dfa6ff
python scripts/cli.py history delete 08dfa6ff --yes   # geen bevestiging
```

---

### `evaluate` — Evalueer de RAG-kwaliteit

```bash
python scripts/cli.py evaluate
python scripts/cli.py evaluate --verbose
python scripts/cli.py evaluate --output results/eval_$(date +%Y%m%d).json
python scripts/cli.py evaluate --eval-file /pad/naar/mijn_eval.json
```

| Optie | Beschrijving |
|---|---|
| `--eval-file PATH` | Pad naar evaluatiebestand (standaard: `eval/evaluation_set.json`) |
| `--output PATH` | Sla gedetailleerde resultaten op als JSON |
| `--verbose` | Toon pass/fail per vraag terwijl de evaluatie loopt |

Geeft een overzicht met totaalscore, aantal geslaagde/gefaalde vragen en het aandeel vragen zonder antwoord.

---

## Webinterface

De webinterface is een **Next.js 15**-applicatie met Tailwind CSS, die communiceert met de FastAPI-backend via REST.

### Opstarten

```bash
# Stap 1 — backend draaien
cd rag_assistant
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload

# Stap 2 — frontend draaien (apart terminal-venster)
cd rag_assistant/frontend
npm install      # eenmalig
npm run dev
```

Open [http://localhost:3000](http://localhost:3000).

Voor een productiebuild:
```bash
cd rag_assistant/frontend
npm run build
npm start
```

### Pagina's en functies

#### Vragen stellen (`/`)

- Tekstinvoerveld met verzendknop
- Antwoord verschijnt in een opgemaakt blok met bronvermeldingen
- Notities worden getoond wanneer bronnen tegenstrijdig zijn of wanneer de betrouwbaarheid laag is
- Streaming-weergave van het antwoord
- Automatische opslag in de vraaggeschiedenis

#### Documenten (`/documents`)

- Tabel van alle geïndexeerde documenten
- Filterbaar op documentgroep (Official / Historical / Internal / Archived)
- Autoriteitsindicator per document (Zeer hoog / Hoog / Gemiddeld / Laag / Zeer laag) met percentagescore
- Klik op een bestandsnaam om de documentinhoud te bekijken in een modaal dialoogvenster
- Zoekfunctie op bestandsnaam

#### Geschiedenis (`/history`)

- Lijst van eerder gestelde vragen, gesorteerd op datum
- Zoeken op vraagtekst
- Filter op vastgepinde vragen
- Detail-weergave per vraag met volledig antwoord, bronnen en vertrouwensniveau
- Vragen vastzetten (pin) of verwijderen

#### Instellingen (`/settings`)

- Overzicht van de actieve configuratie (modellen, retrieval-parameters)
- Mogelijkheid om opnieuw te indexeren vanuit de interface

---

## Project Structure

```
rag_assistant/
├── app/
│   ├── main.py                    # FastAPI application
│   ├── config.py                  # All configuration constants
│   ├── schemas.py                 # Pydantic models
│   ├── prompts.py                 # LLM prompt templates
│   ├── constants.py               # Keyword lists, disclaimer phrases
│   ├── ingestion/
│   │   ├── loader.py              # File discovery and loading
│   │   ├── metadata_inference.py  # Authority classification
│   │   ├── normalizer.py          # Text cleanup
│   │   ├── chunker.py             # Structure-aware chunking
│   │   └── index_builder.py       # Orchestrates full ingestion
│   ├── retrieval/
│   │   ├── embedder.py            # OpenAI embedding wrapper
│   │   ├── vector_store.py        # ChromaDB wrapper
│   │   ├── bm25_store.py          # BM25 keyword search
│   │   ├── hybrid_search.py       # Score fusion
│   │   ├── reranker.py            # Heuristic reranking
│   │   └── retrieval_pipeline.py  # Full retrieval orchestrator
│   └── generation/
│       ├── context_builder.py     # Format chunks for prompt
│       ├── answer_generator.py    # LLM call + output parsing
│       └── guards.py              # Anti-hallucination checks
├── scripts/
│   ├── cli.py                     # Typer CLI — alle commando's (ask/ingest/rebuild/status/docs/history/evaluate)
│   ├── ingest.py                  # Eenvoudig ingest-script (zonder rich output)
│   ├── ask.py                     # Eenvoudig vraag-script (zonder rich output)
│   └── evaluate.py                # Evaluatie-script
├── frontend/                      # Next.js 15 webinterface
│   ├── src/app/                   # Pagina's: /, /documents, /history, /settings
│   ├── src/components/            # React-componenten (ask, documents, layout, ui)
│   └── src/lib/                   # API-client en TypeScript-types
├── tests/
│   ├── test_metadata_inference.py
│   ├── test_chunking.py
│   ├── test_retrieval.py
│   ├── test_generation.py
│   └── test_end_to_end.py
├── eval/
│   └── evaluation_set.json        # 15 test questions
├── data/                          # Generated at runtime
│   ├── raw_docs/
│   ├── chroma/
│   └── bm25/
├── requirements.txt
├── .env.example
└── README.md
```

## How messy docs are handled

The document set deliberately contains:

1. **Duplicated content** (e.g. `supplier_contracts.md` ≈ `supplier_workflow`) → handled by near-duplicate deduplication in context builder
2. **Archived specs** (`archived_specs_2019.md`) → flagged via filename + disclaimer detection, authority score 0.3, penalty of −0.15 in ranking
3. **Internal notes** (`engeneering_notes.txt`) → detected by filename keywords + content disclaimers, authority score 0.5, penalty −0.10
4. **Slack dumps** (`engeneering_slack_dump.txt`) → lowest non-archived authority (0.4), penalised in scoring
5. **Contradictions** (block-level invoicing mentioned in archived docs but denied in current docs) → official docs rank higher; LLM prompt instructs to prefer current/official and explain conflicts

## Improvements with more time

- **Cross-encoder reranking** (e.g. `cross-encoder/ms-marco-MiniLM-L-6-v2`) for better relevance scoring
- **Token-based chunking** with `tiktoken` instead of character-based
- **Query expansion** using LLM to generate search variants
- **Streaming responses** for better UX
- **Chunk-level citation** (linking specific answer sentences to specific chunks)
- **Persistent evaluation dashboard** tracking quality over time
- **Multi-language support** (the system prompt currently assumes English)
- **Document versioning** to track when docs are updated and re-index incrementally
