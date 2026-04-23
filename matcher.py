"""
matcher.py
CLI: parse tenders > build BM25 index > rank per profile > summarize > save.
Optional: --use-embeddings for hybrid BM25 + semantic scoring.
"""

import argparse
import json
import re
import time
from pathlib import Path

import numpy as np
from rank_bm25 import BM25Okapi

# ---------------------------------------------------------------------------
# Stopwords (EN + FR combined)
# ---------------------------------------------------------------------------

STOPWORDS = {
    # English
    "a",
    "an",
    "the",
    "and",
    "or",
    "but",
    "in",
    "on",
    "at",
    "to",
    "for",
    "of",
    "with",
    "by",
    "from",
    "is",
    "are",
    "was",
    "were",
    "be",
    "been",
    "that",
    "this",
    "it",
    "its",
    "we",
    "our",
    "you",
    "your",
    "they",
    "their",
    # French
    "le",
    "la",
    "les",
    "un",
    "une",
    "des",
    "et",
    "ou",
    "en",
    "au",
    "aux",
    "de",
    "du",
    "par",
    "pour",
    "sur",
    "dans",
    "est",
    "sont",
    "que",
    "qui",
    "ce",
    "se",
    "il",
    "ils",
    "elle",
    "elles",
    "nous",
    "vous",
}

# ---------------------------------------------------------------------------
# Parsing layer
# ---------------------------------------------------------------------------

EN_PATTERNS = {
    "title": re.compile(r"TITLE:\s*(.+)", re.IGNORECASE),
    "sector": re.compile(r"SECTOR:\s*(.+)", re.IGNORECASE),
    "budget": re.compile(r"BUDGET:\s*USD\s*([\d,]+)", re.IGNORECASE),
    "deadline": re.compile(r"DEADLINE:\s*(.+)", re.IGNORECASE),
    "region": re.compile(r"REGION:\s*(.+)", re.IGNORECASE),
    "eligibility": re.compile(r"ELIGIBILITY:\s*(.+)", re.IGNORECASE),
}

FR_PATTERNS = {
    "title": re.compile(r"TITRE:\s*(.+)", re.IGNORECASE),
    "sector": re.compile(r"SECTEUR:\s*(.+)", re.IGNORECASE),
    "budget": re.compile(r"BUDGET:\s*USD\s*([\d,]+)", re.IGNORECASE),
    "deadline": re.compile(r"DATE LIMITE:\s*(.+)", re.IGNORECASE),
    "region": re.compile(r"REGION:\s*(.+)", re.IGNORECASE),
    "eligibility": re.compile(r"ELIGIBILITE:\s*(.+)", re.IGNORECASE),
}


def detect_language(text: str) -> str:
    """Detect language; check FR headers first to avoid langdetect non-determinism."""
    header_zone = text[:200]
    if re.search(
        r"TITRE:|DATE LIMITE:|ELIGIBILITE:|SECTEUR:", header_zone, re.IGNORECASE
    ):
        return "fr"
    try:
        from langdetect import detect

        return detect(text)
    except Exception:
        return "en"


def parse_tender(filepath: Path) -> dict:
    """Extract structured fields from a tender .txt file."""
    text = filepath.read_text(encoding="utf-8")
    lang = detect_language(text)
    patterns = FR_PATTERNS if lang == "fr" else EN_PATTERNS

    def _extract(field):
        m = patterns[field].search(text)
        return m.group(1).strip() if m else ""

    raw_budget = _extract("budget").replace(",", "")
    try:
        budget_usd = int(raw_budget)
    except ValueError:
        budget_usd = 0

    return {
        "tender_id": filepath.stem,
        "language": lang,
        "title": _extract("title"),
        "sector": _extract("sector").lower(),
        "budget_usd": budget_usd,
        "deadline": _extract("deadline"),
        "region": _extract("region"),
        "eligibility": _extract("eligibility"),
        "full_text": text,
    }


def normalize_text(text: str) -> list[str]:
    """Lowercase > strip punctuation > split > remove stopwords."""
    text = text.lower()
    text = re.sub(r"[^\w\s]", " ", text)
    tokens = text.split()
    return [t for t in tokens if t not in STOPWORDS and len(t) > 1]


def load_tenders(tenders_dir: Path) -> list[dict]:
    """Parse all .txt files in tenders_dir, return sorted by tender_id."""
    tenders = [parse_tender(p) for p in sorted(tenders_dir.glob("*.txt"))]
    return sorted(tenders, key=lambda t: t["tender_id"])


# ---------------------------------------------------------------------------
# Indexing layer
# ---------------------------------------------------------------------------


def build_bm25_index(tenders: list[dict]) -> BM25Okapi:
    corpus = [normalize_text(t["full_text"]) for t in tenders]
    return BM25Okapi(corpus)


def build_embedding_index(tenders: list[dict], model) -> np.ndarray:
    texts = [f"{t['title']} {t['sector']} {t['eligibility']}" for t in tenders]
    embeddings = model.encode(texts, batch_size=32, show_progress_bar=False)
    return embeddings.astype(np.float32)


# ---------------------------------------------------------------------------
# Scoring layer
# ---------------------------------------------------------------------------


def _minmax(v: np.ndarray) -> np.ndarray:
    lo, hi = v.min(), v.max()
    return (v - lo) / (hi - lo + 1e-9)


def score_semantic(query_text: str, tender_embeddings: np.ndarray, model) -> np.ndarray:
    q_emb = model.encode([query_text], show_progress_bar=False)[0].astype(np.float32)
    norms = np.linalg.norm(tender_embeddings, axis=1) * np.linalg.norm(q_emb) + 1e-9
    return (tender_embeddings @ q_emb) / norms


def hybrid_score(
    bm25_scores: np.ndarray, sem_scores: np.ndarray, alpha: float = 0.5
) -> np.ndarray:
    return (1 - alpha) * _minmax(bm25_scores) + alpha * _minmax(sem_scores)


def rank_profile(
    profile: dict,
    tenders: list[dict],
    bm25: BM25Okapi,
    top_k: int,
    embedding_index: np.ndarray | None = None,
    model=None,
) -> list[dict]:
    query = f"{profile['needs_text']} {profile['sector']} {profile['country']}"
    query_tokens = normalize_text(query)

    bm25_raw = np.array(bm25.get_scores(query_tokens))

    if embedding_index is not None and model is not None:
        sem_raw = score_semantic(query, embedding_index, model)
        scores = hybrid_score(bm25_raw, sem_raw)
    else:
        scores = _minmax(bm25_raw)

    ranked_idx = np.argsort(-scores)[:top_k]
    results = []
    for rank, idx in enumerate(ranked_idx, start=1):
        t = dict(tenders[idx])
        t["score"] = float(scores[idx])
        t["rank"] = rank
        results.append(t)
    return results


# ---------------------------------------------------------------------------
# Summarization layer
# ---------------------------------------------------------------------------

SUMMARY_EN = (
    "This tender ({title}) offers USD {budget} for {sector} initiatives in {region}. "
    "Deadline: {deadline}. Your organization in {country} meets the eligibility criteria: "
    "{eligibility_snippet}. This is a strong match for your focus on {needs_snippet}."
)

SUMMARY_FR = (
    "Cet appel d'offres ({title}) propose USD {budget} pour des initiatives dans le "
    "secteur {sector} en {region}. Date limite: {deadline}. Votre organisation au "
    "{country} repond aux criteres d'eligibilite: {eligibility_snippet}. "
    "Il correspond a vos besoins: {needs_snippet}."
)


def _summarize(profile: dict, tender: dict) -> str:
    lang = profile["languages"][0]  # prefer first declared language
    template = SUMMARY_FR if lang == "fr" else SUMMARY_EN

    eligibility_snippet = tender["eligibility"][:60]
    needs_snippet = profile["needs_text"][:60]

    summary = template.format(
        title=tender["title"],
        budget=f"{tender['budget_usd']:,}",
        sector=tender["sector"],
        region=tender["region"],
        deadline=tender["deadline"],
        country=profile["country"],
        eligibility_snippet=eligibility_snippet,
        needs_snippet=needs_snippet,
    )
    assert len(summary.split()) <= 80, (
        f"Summary too long ({len(summary.split())} words) for {profile['id']}/{tender['tender_id']}"
    )
    return summary


def save_summary(
    profile_id: str, tender_id: str, rank: int, summary: str, output_dir: Path
) -> None:
    fname = output_dir / f"profile_{profile_id}_tender_{tender_id}.md"
    content = f"# Match: {profile_id} × {tender_id}\n\n**Rank:** {rank}\n\n{summary}\n"
    fname.write_text(content, encoding="utf-8")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def main():
    parser = argparse.ArgumentParser(description="Multilingual Grant & Tender Matcher")
    parser.add_argument("--profiles", default="data/profiles.json", type=Path)
    parser.add_argument("--tenders", default="tenders/", type=Path)
    parser.add_argument("--output", default="summaries/", type=Path)
    parser.add_argument("--topk", default=5, type=int)
    parser.add_argument("--use-embeddings", action="store_true")
    parser.add_argument("--alpha", default=0.5, type=float)
    parser.add_argument(
        "--profile",
        nargs="+",
        metavar="ID",
        help="Filter profiles, e.g. --profile 02 07  or  --profile P02 P07",
    )
    args = parser.parse_args()

    t0 = time.time()

    def _normalize_id(raw: str) -> str:
        raw = raw.upper().lstrip("P")
        return f"P{int(raw):02d}"

    all_profiles = json.loads(args.profiles.read_text(encoding="utf-8"))
    if args.profile:
        want = {_normalize_id(pid) for pid in args.profile}
        profiles = [p for p in all_profiles if p["id"] in want]
        missing = want - {p["id"] for p in profiles}
        if missing:
            print(f"Warning: unknown profile IDs: {missing}")
    else:
        profiles = all_profiles

    tenders = load_tenders(args.tenders)
    print(
        f"Loaded {len(tenders)} tenders, {len(profiles)} profiles  [{time.time() - t0:.1f}s]"
    )

    bm25 = build_bm25_index(tenders)
    print(f"BM25 index built  [{time.time() - t0:.1f}s]")

    embedding_index = None
    model = None
    if args.use_embeddings:
        from sentence_transformers import SentenceTransformer

        model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
        embedding_index = build_embedding_index(tenders, model)
        print(
            f"Embedding index built {embedding_index.shape}  [{time.time() - t0:.1f}s]"
        )

    args.output.mkdir(parents=True, exist_ok=True)

    total_summaries = 0
    for profile in profiles:
        results = rank_profile(
            profile,
            tenders,
            bm25,
            args.topk,
            embedding_index=embedding_index,
            model=model,
        )
        print(f"\n{'=' * 60}")
        print(
            f"Profile {profile['id']} | {profile['sector']} | {profile['country']} | lang={profile['languages']}"
        )
        print(f"{'=' * 60}")
        for match in results:
            summary = _summarize(profile, match)
            save_summary(
                profile["id"], match["tender_id"], match["rank"], summary, args.output
            )
            total_summaries += 1
            print(
                f"  [{match['rank']}] {match['tender_id']}  score={match['score']:.3f}  {match['sector']}  {match['language'].upper()}  USD {match['budget_usd']:,}  {match['deadline']}"
            )
            # print(f"       {summary}")
            print(f"       {summary[:150]}...")

    elapsed = time.time() - t0
    print(
        f"\nDone: {total_summaries} summaries saved to {args.output}/  [{elapsed:.1f}s]"
    )


if __name__ == "__main__":
    main()
