"""Retrieval: BM25, LM Dirichlet, baseline, query expansion, dan Rocchio."""
from __future__ import annotations

import html
import math
import re
from collections import defaultdict
from typing import Any

from elasticsearch import Elasticsearch, NotFoundError

from src.config import INDEX_BASELINE, INDEX_CUSTOM_BM25, INDEX_CUSTOM_LM
from src.index_es import get_client
from src.preprocess import SYNONYM_MAP, clean_text, preprocess_query, preprocess_tokens

CONFIGS: dict[str, dict[str, Any]] = {
    "bm25_custom": {"index": INDEX_CUSTOM_BM25, "label": "BM25 — custom preprocessing", "mode": "custom"},
    "lm_custom": {"index": INDEX_CUSTOM_LM, "label": "LM Dirichlet — custom preprocessing", "mode": "custom"},
    "bm25_baseline": {"index": INDEX_BASELINE, "label": "BM25 — baseline StandardAnalyzer", "mode": "baseline"},
}


# ---------------------------------------------------------------------------
# Query expansion
# ---------------------------------------------------------------------------
def expand_query(query: str, *, mode: str = "custom") -> tuple[str, list[dict]]:
    if mode == "custom":
        base_tokens = preprocess_tokens(query)
    else:
        base_tokens = re.findall(r"[a-z]+", clean_text(query).lower())
    if not base_tokens:
        return "", []

    details: list[dict] = []
    parts: list[str] = []
    for token in base_tokens:
        candidates: list[str] = []
        if token in SYNONYM_MAP:
            for synonym in sorted(SYNONYM_MAP[token]):
                if mode == "custom":
                    for stem in preprocess_tokens(synonym):
                        if stem != token and stem not in candidates:
                            candidates.append(stem)
                else:
                    if synonym != token and synonym not in candidates:
                        candidates.append(synonym)
        group = [token] + candidates
        parts.append("(" + " OR ".join(f"{t}^1.0" if i == 0 else f"{t}^0.7" for i, t in enumerate(group)) + ")")
        if candidates:
            details.append({"term": token, "added": candidates})
    return " ".join(parts), details


# ---------------------------------------------------------------------------
# Search
# ---------------------------------------------------------------------------
def _query_text(query: str, mode: str) -> str:
    return preprocess_query(query) if mode == "custom" else clean_text(query)


def build_query(query: str, *, mode: str, use_expansion: bool = False, artist: str | None = None) -> tuple[dict, str, list[dict]]:
    details: list[dict] = []
    if use_expansion:
        query_text, details = expand_query(query, mode=mode)
        base: dict = {"query_string": {"query": query_text, "fields": ["title^2", "lyrics"], "default_operator": "OR"}}
    else:
        query_text = _query_text(query, mode)
        base = {"multi_match": {"query": query_text, "fields": ["title^2", "lyrics"], "type": "best_fields", "operator": "or"}}

    es_query = {"bool": {"must": [base], "filter": [{"term": {"artist": artist}}]}} if artist else base
    return es_query, query_text, details


def highlight_snippet(text: str, terms: list[str], width: int = 260) -> str:
    text = re.sub(r"\s+", " ", text or "").strip()
    if not text:
        return ""
    terms = [t for t in dict.fromkeys(terms) if len(t) >= 2]
    if terms:
        pattern = re.compile(r"\b(" + "|".join(re.escape(t) for t in sorted(terms, key=len, reverse=True)) + r")\b", re.IGNORECASE)
        match = pattern.search(text)
        if match:
            start = max(0, match.start() - 80)
            end = min(len(text), start + width)
            snippet = text[start:end]
            if start > 0:
                snippet = "…" + snippet
            if end < len(text):
                snippet += "…"
            escaped = html.escape(snippet)
            return pattern.sub(lambda m: f"<mark>{m.group(0)}</mark>", escaped)
    snippet = text[:width] + ("…" if len(text) > width else "")
    return html.escape(snippet)


def _format_hit(hit: dict, terms: list[str]) -> dict:
    source = hit.get("_source", {})
    return {
        "doc_id": source.get("doc_id", hit.get("_id", "")),
        "title": source.get("title_raw", source.get("title", "")),
        "artist": source.get("artist", ""),
        "url": source.get("url", ""),
        "score": float(hit.get("_score") or 0.0),
        "lyrics_raw": source.get("lyrics_raw", ""),
        "snippet": highlight_snippet(source.get("lyrics_raw", ""), terms),
    }


def search(query: str, *, config: str = "bm25_custom", top_k: int = 10, use_expansion: bool = False,
           artist: str | None = None, client: Elasticsearch | None = None) -> dict:
    if config not in CONFIGS:
        raise ValueError(f"Config tidak dikenal: {config}")
    cfg = CONFIGS[config]
    client = client or get_client()
    es_query, query_text, details = build_query(query, mode=cfg["mode"], use_expansion=use_expansion, artist=artist)
    if not query_text:
        return {"results": [], "query_used": "", "expansion": [], "config": config}
    response = client.search(index=cfg["index"], query=es_query, size=top_k)
    terms = re.findall(r"[a-z]+", query.lower()) + re.findall(r"[a-z]+", query_text)
    results = [_format_hit(hit, terms) for hit in response["hits"]["hits"]]
    return {"results": results, "query_used": query_text, "expansion": details, "config": config, "total": response["hits"].get("total", {}).get("value", len(results))}


def search_with_body(es_query: dict, *, config: str = "bm25_custom", top_k: int = 10, terms: list[str] | None = None,
                     client: Elasticsearch | None = None) -> list[dict]:
    cfg = CONFIGS[config]
    client = client or get_client()
    response = client.search(index=cfg["index"], query=es_query, size=top_k)
    return [_format_hit(hit, terms or []) for hit in response["hits"]["hits"]]


def available_artists(client: Elasticsearch | None = None, size: int = 500) -> list[str]:
    client = client or get_client()
    response = client.search(index=INDEX_CUSTOM_BM25, size=0, aggs={"artists": {"terms": {"field": "artist", "size": size}}})
    buckets = response.get("aggregations", {}).get("artists", {}).get("buckets", [])
    return [b["key"] for b in buckets]


# ---------------------------------------------------------------------------
# Rocchio
# ---------------------------------------------------------------------------
def _term_vector(client: Elasticsearch, index: str, doc_id: str) -> dict[str, float]:
    try:
        response = client.termvectors(index=index, id=doc_id, fields=["lyrics"], term_statistics=True, positions=False, offsets=False)
    except NotFoundError:
        return {}
    terms = response.get("term_vectors", {}).get("lyrics", {}).get("terms", {})
    if not terms:
        return {}
    n_docs = max(1, client.count(index=index)["count"])
    raw: dict[str, float] = {}
    for term, info in terms.items():
        tf = float(info.get("term_freq", 0))
        df = float(info.get("doc_freq", 1))
        if tf <= 0:
            continue
        idf = math.log(1.0 + n_docs / (df + 1.0))
        raw[term] = (1.0 + math.log(tf)) * idf
    norm = math.sqrt(sum(v * v for v in raw.values()))
    return {t: v / norm for t, v in raw.items()} if norm > 0 else raw


def _mean_vector(vectors: list[dict[str, float]]) -> dict[str, float]:
    if not vectors:
        return {}
    total: dict[str, float] = defaultdict(float)
    for vector in vectors:
        for term, weight in vector.items():
            total[term] += weight
    return {term: value / len(vectors) for term, value in total.items()}


def rocchio_feedback(query: str, relevant_ids: list[str], non_relevant_ids: list[str], *, config: str = "bm25_custom",
                     alpha: float = 1.0, beta: float = 0.75, gamma: float = 0.15, top_terms: int = 25,
                     top_k: int = 10, client: Elasticsearch | None = None) -> dict[str, Any]:
    if config not in CONFIGS:
        raise ValueError(f"Config tidak dikenal: {config}")
    if not relevant_ids:
        raise ValueError("Minimal satu dokumen relevan diperlukan untuk Rocchio.")
    client = client or get_client()
    index = CONFIGS[config]["index"]

    q0_terms = preprocess_tokens(query)
    q0: dict[str, float] = defaultdict(float)
    for term in q0_terms:
        q0[term] += 1.0
    norm = math.sqrt(sum(v * v for v in q0.values())) or 1.0
    q0 = {term: value / norm for term, value in q0.items()}

    relevant_vectors = [v for v in (_term_vector(client, index, d) for d in relevant_ids) if v]
    non_relevant_vectors = [v for v in (_term_vector(client, index, d) for d in non_relevant_ids) if v]
    if not relevant_vectors:
        raise ValueError("Term vector dokumen relevan kosong.")

    centroid_rel = _mean_vector(relevant_vectors)
    centroid_nonrel = _mean_vector(non_relevant_vectors)

    new_query: dict[str, float] = defaultdict(float)
    for term, weight in q0.items():
        new_query[term] += alpha * weight
    for term, weight in centroid_rel.items():
        new_query[term] += beta * weight
    for term, weight in centroid_nonrel.items():
        new_query[term] -= gamma * weight

    ranked = sorted(new_query.items(), key=lambda item: item[1], reverse=True)
    positive = [(term, weight) for term, weight in ranked if weight > 0][:top_terms]
    negative = sorted([(term, weight) for term, weight in ranked if weight < 0], key=lambda item: item[1])[:5]

    should = [{"term": {"lyrics": {"value": term, "boost": max(weight, 0.01)}}} for term, weight in positive]
    must_not = [{"term": {"lyrics": term}} for term, _ in negative]
    es_query = {"bool": {"should": should, "must_not": must_not, "minimum_should_match": 1}}
    results = search_with_body(es_query, config=config, top_k=top_k, terms=[t for t, _ in positive], client=client)
    return {
        "query_terms": [{"term": t, "weight": round(w, 6)} for t, w in positive],
        "negative_terms": [{"term": t, "weight": round(w, 6)} for t, w in negative],
        "results": results,
        "parameters": {"alpha": alpha, "beta": beta, "gamma": gamma},
    }