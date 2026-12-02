"""Indexing Elasticsearch: client, pembuatan index, dan indexing dokumen."""
from __future__ import annotations

import argparse

import pandas as pd
from elasticsearch import Elasticsearch, helpers

from src.config import (
    BM25_B, BM25_K1, CLEAN_CSV, ES_URL, INDEX_BASELINE, INDEX_CUSTOM_BM25,
    INDEX_CUSTOM_LM, LM_MU, PREPROCESSED_CSV,
)


def get_client() -> Elasticsearch:
    return Elasticsearch(ES_URL, request_timeout=30)


def custom_mapping() -> dict:
    return {
        "properties": {
            "doc_id": {"type": "keyword"},
            "title": {"type": "text", "analyzer": "whitespace", "term_vector": "with_positions_offsets"},
            "lyrics": {"type": "text", "analyzer": "whitespace", "term_vector": "with_positions_offsets"},
            "title_raw": {"type": "text", "index": False},
            "lyrics_raw": {"type": "text", "index": False},
            "artist": {"type": "keyword"},
            "url": {"type": "keyword", "index": False},
            "source": {"type": "keyword"},
            "crawled_at": {"type": "date"},
            "token_count": {"type": "integer"},
        }
    }


def baseline_mapping() -> dict:
    return {
        "properties": {
            "doc_id": {"type": "keyword"},
            "title": {"type": "text", "analyzer": "standard", "term_vector": "with_positions_offsets"},
            "lyrics": {"type": "text", "analyzer": "standard", "term_vector": "with_positions_offsets"},
            "title_raw": {"type": "text", "index": False},
            "lyrics_raw": {"type": "text", "index": False},
            "artist": {"type": "keyword"},
            "url": {"type": "keyword", "index": False},
            "source": {"type": "keyword"},
            "crawled_at": {"type": "date"},
            "token_count": {"type": "integer"},
        }
    }


def base_settings(similarity: dict) -> dict:
    return {"number_of_shards": 1, "number_of_replicas": 0, "similarity": {"default": similarity}}


def create_indices(recreate: bool = False) -> None:
    client = get_client()
    specs = [
        (INDEX_CUSTOM_BM25, base_settings({"type": "BM25", "k1": BM25_K1, "b": BM25_B}), custom_mapping()),
        (INDEX_CUSTOM_LM, base_settings({"type": "LMDirichlet", "mu": LM_MU}), custom_mapping()),
        (INDEX_BASELINE, base_settings({"type": "BM25", "k1": BM25_K1, "b": BM25_B}), baseline_mapping()),
    ]
    for name, settings, mapping in specs:
        exists = client.indices.exists(index=name)
        if exists and not recreate:
            print(f"[skip] {name} sudah ada")
            continue
        if exists:
            client.indices.delete(index=name)
            print(f"[delete] {name}")
        client.indices.create(index=name, settings={"index": settings}, mappings=mapping)
        print(f"[create] {name}")


def build_actions(df: pd.DataFrame, index: str, *, custom: bool) -> list[dict]:
    actions = []
    for row in df.itertuples():
        source = {
            "doc_id": row.doc_id, "artist": row.artist, "title_raw": row.title,
            "lyrics_raw": row.lyrics_clean, "url": row.url, "source": row.source,
            "crawled_at": row.crawled_at, "token_count": int(row.token_count),
        }
        if custom:
            source["title"] = row.title_processed
            source["lyrics"] = row.lyrics_processed
        else:
            source["title"] = row.title
            source["lyrics"] = row.lyrics_clean
        actions.append({"_index": index, "_id": row.doc_id, "_source": source})
    return actions


def index_documents(recreate: bool = False) -> None:
    if recreate:
        create_indices(recreate=True)
    clean = pd.read_csv(CLEAN_CSV).fillna("")
    processed = pd.read_csv(PREPROCESSED_CSV).fillna("")
    df = clean.merge(processed[["doc_id", "title_processed", "lyrics_processed", "token_count"]], on="doc_id", how="inner")
    if df.empty:
        raise SystemExit("Korpus kosong. Jalankan crawl dan dedupe dulu.")
    client = get_client()
    for index, custom in ((INDEX_CUSTOM_BM25, True), (INDEX_CUSTOM_LM, True), (INDEX_BASELINE, False)):
        if not client.indices.exists(index=index):
            create_indices(recreate=False)
        actions = build_actions(df, index, custom=custom)
        success, errors = helpers.bulk(client.options(request_timeout=180), actions, chunk_size=200, raise_on_error=False)
        client.indices.refresh(index=index)
        count = client.count(index=index)["count"]
        print(f"[index] {index}: indexed={success} errors={len(errors)} total={count}")
        if errors:
            print(errors[:2])


def main() -> None:
    parser = argparse.ArgumentParser(description="Buat index dan index dokumen ke Elasticsearch")
    parser.add_argument("--recreate", action="store_true")
    parser.add_argument("--create-only", action="store_true")
    args = parser.parse_args()
    if args.create_only:
        create_indices(recreate=args.recreate)
    else:
        index_documents(recreate=args.recreate)


if __name__ == "__main__":
    main()