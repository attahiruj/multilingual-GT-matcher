# Process Log

**Name**: Attahiru Jibril  
**Date**: 2026-04-23

---

## Hour 1

- Read the task specification and data generator requirements
- used Chatgpt to create random boilerplate for bureaucratese
- Wrote `generate_data.py` using the templates generated
- Used Claude to generate parts of the `generate_data.py` script

```text
Tool: Write (create/edit generate_data.py)
Prompt: Write build_en_templates() and build_fr_templates() with 6-sector template strings and bilingual field headers
Prompt: Write generate_tenders() with seeded RNG, 24/16 language split, and metadata return
Prompt: Write generate_gold_matches() with _score_pair(), sort key, and FR language swap edge case
Prompt: Suggest local-review-uncommitted for generate_data.py
```

---

## Hour 2

- Reviewed the guide for `matcher.py` covering parsing, indexing, scoring, summarization, and CLI layers
- Used Claude Code to implement `matcher.py` end-to-end
- Ran `matcher.py` BM25-only baseline to generate summaries
- Verified French summaries for FR-only profiles (P03, P04, P08) render correctly in French template
- Added `--profile` filter flag to CLI to support live demo of specific profiles (P02, P07)

```text
Tool: Claude Code (implement matcher.py)
Prompt: Create a plan to write matcher.py covering parsing, BM25 indexing, scoring, and summarization layers
Prompt: Implement matcher.py with detect_language (FR header check before langdetect), parse_tender with dual EN/FR regex patterns, normalize_text with combined stopword set, and BM25Okapi index
Prompt: Add hybrid scoring (_minmax with +1e-9 guard, score_semantic cosine similarity, hybrid_score), rank_profile returning top-k with score and rank fields, EN/FR summary templates with assert <= 80 words, and argparse CLI inside main()
```

---

## Hour 2-3

- Designed and implemented `evaluate.ipynb` for BM25 evaluation against gold matches
- Ran all logic in-process via `import matcher`
- Built per-profile results table with colour-coded recall and ★-annotated top-5 tenders
- Identified worst-3 profiles (P10, P06, P07) and wrote confusion case analysis with root causes

```text
Prompt: Create a plan to tackle implement  evaluate.ipynb covering MRR@5, Recall@5, per-profile table, and confusion cases
Prompt: Implement evaluate.ipynb with imports, in-process matcher run, MRR@5, Recall@5, per-profile styled table, and confusion case analysis for worst-3 profiles
Prompt: Given the output are everything in order? (verified cell IDs, headings, metric ranges, applymap deprecation)
```

## Hour 3-4

- Draft `village_agent.md
