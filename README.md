# Multilingual Grant & Tender Matcher (AIMS KTT T2.2)

An automated system that ranks African Union and regional grant tenders for diverse business profiles and generates concise, bilingual (EN/FR) match summaries. This tool is designed to bridge the gap between complex procurement language and rural entrepreneurs.

---

## Project Structure

```text
multilingual-GT-matcher/
├── data/                  # Generated profiles and gold matches
│   ├── profiles.json      # 10 synthetic business profiles
│   └── gold_matches.csv   # Expert-curated ground truth (3 matches/profile)
├── tenders/               # 40 synthetic tender .txt files (24 EN, 16 FR)
├── summaries/             # Match summaries (.md) generated at runtime
├── generate_data.py       # Synthetic data generation engine
├── matcher.py             # Main CLI: Parsing, Indexing, Ranking, Summarizing
├── evaluate.ipynb         # Performance evaluation (MRR@5, Recall@5)
├── village_agent.md       # Distribution strategy for rural cooperatives
├── process_log.md         # Detailed development timeline
└── requirements.txt       # Project dependencies
```

## Clone

```bash
git clone https://github.com/attahiruj/multilingual-GT-matcher.git
cd multilingual-GT-matcher
```

---

## Environment Setup

**Requirements:** Python 3.12+

```bash
# Create virtual environment
python -m venv .venv

# Activate (Windows)
.venv\Scripts\activate

# Activate (Linux/Mac)
source .venv/bin/activate

# Install dependencies
pip install -e .
```

Or with uv:

```bash
uv sync
```

Or with `requirements.txt`:

```bash
# Create virtual environment
python -m venv .venv

# Activate (Windows)
.venv\Scripts\activate

# Activate (Linux/Mac)
source .venv/bin/activate

# Install from requirements.txt
pip install -r requirements.txt
```

---

## Data Generation

The `generate_data.py` script creates a reproducible synthetic dataset for testing:

- **Tenders**: 40 documents across 6 sectors (agritech, healthtech, fintech, edtech, cleantech, logistics). It uses a 60/40 EN-FR language split with realistic "bureaucratese" boilerplate.
- **Profiles**: 10 fixed business profiles across Rwanda, Kenya, Senegal, DRC, and Ethiopia, including sector focus and specific "needs text".
- **Gold Matches**: A ground-truth set of the top 3 matches per profile, scored based on sector alignment, regional overlap, and keyword relevance.

---

## Quickstart

```bash
# Install dependencies
pip install -r requirements.txt

# 1. Generate synthetic data (tenders, profiles, gold matches)
python generate_data.py

# 2. Run the matcher (BM25 baseline)
python matcher.py --profiles data/profiles.json --tenders tenders/ --topk 5

# 3. (Optional) Run with hybrid embedding-based retrieval
python matcher.py --profiles data/profiles.json --tenders tenders/ --use-embeddings

# 4. (Optional) Run for a single profile (or a subset)
python matcher.py --profile P02
python matcher.py --profile 02
python matcher.py --profile P02 P07 --use-embeddings
```

---

## Pipeline Overview

1. **Parse**: Extract text and metadata from EN/FR tender documents using dual-language regex patterns.
2. **Index**: Build a BM25 index (default) or multilingual embedding vectors (optional, `--use-embeddings`).
3. **Rank**: Score tenders against each business profile; hybrid mode linearly combines both scores.
4. **Summarize**: Fill an EN or FR template with matched tender fields, capped at 80 words.
5. **Evaluate**: Benchmark against expert-curated gold matches using MRR@5 and Recall@5.

---

## Retrieval Approaches

### Default — BM25 (`rank-bm25`)

No model, no internet required. Tenders and profile queries are tokenized and stop-word filtered (combined EN+FR list), then scored with BM25Okapi. Fast and fully offline.

### Optional — Hybrid BM25 + Semantic (`--use-embeddings`)

Adds dense retrieval using [`paraphrase-multilingual-MiniLM-L12-v2`](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2). The model is downloaded automatically from Hugging Face on first run and cached at `~/.cache/huggingface/`. BM25 and cosine similarity scores are min-max normalized then combined:

```text
score = α × semantic + (1 − α) × BM25   (default α = 0.5)
```

---

## Key Artifacts

- **[Evaluation Results](evaluate.ipynb)**: Benchmarking against `gold_matches.csv` using **MRR@5** and **Recall@5**.
- **[Matcher CLI](matcher.py)**: Core tool for parsing, indexing, ranking, and summarizing tenders.
- **[Village Agent Design](village_agent.md)**: Product strategy for reaching illiterate cooperative leaders via WhatsApp Audio.
- **[Process Log](process_log.md)**: Detailed development timeline and tool usage.
