"""Filter bahasa, duplicate checking, dan pembuatan korpus bersih/preprocessed."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.config import CLEAN_CSV, DUPLICATE_DIR, FIGURES_DIR, PREPROCESSED_CSV, PREPROCESSED_JSONL, PROCESSED_DIR, RAW_CSV, REPORTS_DIR
from src.preprocess import clean_text, preprocess_document

ID_WORDS = {
    "yang","dan","di","ke","dari","aku","kamu","kau","tidak","tak","bukan","jangan","cinta","rindu","hati",
    "untuk","dengan","ini","itu","kita","kami","mereka","dia","saya","ada","bisa","akan","sudah","telah",
    "sedang","karena","jika","bila","saat","waktu","malam","siang","hujan","bintang","mimpi","ibu","ayah",
    "tuhan","dunia","hidup","mati","pergi","datang","kembali","lagi","saja","juga","pun","lah","kah","nya","ku","mu","kalian",
}
TOKEN_RE = re.compile(r"[a-z]+")


def language_stats(text: str) -> tuple[int, float, int]:
    tokens = TOKEN_RE.findall(text.lower())
    if not tokens:
        return 0, 0.0, 0
    hits = sum(1 for t in tokens if t in ID_WORDS)
    return hits, hits / len(tokens), len(tokens)


def is_indonesian(text: str) -> bool:
    hits, ratio, n_tokens = language_stats(text)
    if n_tokens < 20:
        return hits >= 2
    return hits >= 4 and ratio >= 0.035


def normalized_hash(text: str) -> str:
    text = re.sub(r"[^a-z0-9\s]", " ", text.lower())
    text = re.sub(r"\s+", " ", text).strip()
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def truncate(text: str, limit: int = 120) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    return text[:limit] + ("…" if len(text) > limit else "")


def build_duplicate_report(df: pd.DataFrame, *, threshold: float, report_threshold: float):
    work = df.copy().reset_index(drop=True)
    work["lyrics_clean"] = work["lyrics_raw"].map(clean_text)
    work["norm_hash"] = work["lyrics_clean"].map(normalized_hash)
    work["clean_len"] = work["lyrics_clean"].str.len()

    exact_groups: dict[str, list[int]] = {}
    for idx, digest in enumerate(work["norm_hash"]):
        exact_groups.setdefault(digest, []).append(idx)
    pairs = []
    for digest, indices in exact_groups.items():
        if len(indices) < 2:
            continue
        for a in range(len(indices)):
            for b in range(a + 1, len(indices)):
                pairs.append({"i": indices[a], "j": indices[b], "similarity": 1.0, "method": "exact_sha256"})

    tfidf = TfidfVectorizer(lowercase=True, ngram_range=(1, 2), min_df=1, max_features=60000, sublinear_tf=True)
    matrix = tfidf.fit_transform(work["lyrics_clean"].fillna(""))
    sim = cosine_similarity(matrix)
    n = len(work)
    for i in range(n):
        for j in range(i + 1, n):
            score = float(sim[i, j])
            if score >= report_threshold:
                pairs.append({"i": i, "j": j, "similarity": score, "method": "cosine_tfidf"})
    pairs.sort(key=lambda p: p["similarity"], reverse=True)

    order = sorted(range(n), key=lambda idx: (-work.loc[idx, "clean_len"], work.loc[idx, "doc_id"]))
    removed_by: dict[int, tuple[int, float, str]] = {}
    kept: set[int] = set()
    for idx in order:
        if idx in removed_by:
            continue
        kept.add(idx)
        for other in order:
            if other == idx or other in removed_by or other in kept:
                continue
            score = float(sim[idx, other])
            if score >= threshold:
                removed_by[other] = (idx, score, "cosine_tfidf" if score < 0.999999 else "exact_sha256")

    report_rows = []
    for pair_no, pair in enumerate(pairs, 1):
        i, j, score = pair["i"], pair["j"], pair["similarity"]
        if score >= threshold:
            if i in removed_by and removed_by[i][0] == j:
                kept_id, removed_id, status = work.loc[j, "doc_id"], work.loc[i, "doc_id"], "removed"
            elif j in removed_by and removed_by[j][0] == i:
                kept_id, removed_id, status = work.loc[i, "doc_id"], work.loc[j, "doc_id"], "removed"
            else:
                kept_id = work.loc[removed_by[i][0], "doc_id"] if i in removed_by else work.loc[i, "doc_id"]
                removed_id = work.loc[i, "doc_id"] if i in removed_by else work.loc[j, "doc_id"]
                status = "removed"
        else:
            kept_id, removed_id, status = "", "", "flagged_review"
        report_rows.append({
            "pair_id": f"D-{pair_no:04d}", "doc_id_1": work.loc[i, "doc_id"], "title_1": work.loc[i, "title"],
            "artist_1": work.loc[i, "artist"], "url_1": work.loc[i, "url"], "doc_id_2": work.loc[j, "doc_id"],
            "title_2": work.loc[j, "title"], "artist_2": work.loc[j, "artist"], "url_2": work.loc[j, "url"],
            "similarity": round(score, 6), "method": pair["method"], "status": status,
            "kept_doc_id": kept_id, "removed_doc_id": removed_id,
            "reason": "kemiripan teks >= threshold" if status == "removed" else "kemiripan 0.85–0.95, perlu review manual",
        })

    removed_rows = []
    for removed_idx, (kept_idx, score, method) in removed_by.items():
        removed_rows.append({
            "removed_doc_id": work.loc[removed_idx, "doc_id"], "kept_doc_id": work.loc[kept_idx, "doc_id"],
            "similarity": round(score, 6), "method": method,
            "removed_title": work.loc[removed_idx, "title"], "kept_title": work.loc[kept_idx, "title"],
            "removed_url": work.loc[removed_idx, "url"], "kept_url": work.loc[kept_idx, "url"],
        })
    hash_rows = [{"doc_id": r.doc_id, "url": r.url, "sha256": r.norm_hash, "clean_length": r.clean_len, "language": getattr(r, "language", "")} for r in work.itertuples()]
    kept_df = work.loc[sorted(kept)].copy()
    return pd.DataFrame(report_rows), pd.DataFrame(removed_rows), kept_df, pd.DataFrame(hash_rows)


def write_summary(*, total_raw, total_indonesian, final_count, exact_count, near_count, flagged_count, removed_count, threshold, report_threshold, top_pairs, path: Path):
    duplicate_rate = removed_count / total_indonesian * 100 if total_indonesian else 0
    lines = [
        "# Laporan Duplicate Checking", "", "## Metode", "",
        "- **Exact duplicate**: SHA-256 dari teks lirik yang sudah dinormalisasi.",
        "- **Near-duplicate**: cosine similarity TF-IDF (unigram + bigram, sublinear tf).",
        f"- **Threshold hapus**: `>= {threshold:.2f}`.", f"- **Threshold review**: `{report_threshold:.2f} – {threshold:.2f}`.",
        "- **Strategi keep**: dokumen dengan teks lirik terpanjang dipertahankan.", "",
        "## Ringkasan", "", "| Tahap | Jumlah |", "|---|---:|",
        f"| Dokumen crawl mentah | {total_raw} |", f"| Lolos filter bahasa Indonesia | {total_indonesian} |",
        f"| Duplikat exact (SHA-256) | {exact_count} |", f"| Pasangan near-duplicate >= {threshold:.2f} | {near_count} |",
        f"| Pasangan similarity {report_threshold:.2f}–{threshold:.2f} (review) | {flagged_count} |",
        f"| Dokumen duplikat dihapus | {removed_count} |", f"| **Dokumen unik final** | **{final_count}** |",
        f"| Duplicate rate | {duplicate_rate:.1f}% |", "", "## Contoh pasangan duplikat", "",
    ]
    if top_pairs.empty:
        lines.append("Tidak ada pasangan duplikat di atas threshold review.")
    else:
        lines += ["| Pair | Dokumen 1 | Dokumen 2 | Similarity | Status |", "|---|---|---|---:|---|"]
        for row in top_pairs.head(10).itertuples():
            lines.append(f"| {row.pair_id} | {row.doc_id_1} — {truncate(row.title_1, 45)} | {row.doc_id_2} — {truncate(row.title_2, 45)} | {row.similarity:.4f} | {row.status} |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_preprocessing_examples(kept_df: pd.DataFrame, path: Path) -> None:
    lines = ["# Contoh Preprocessing", ""]
    for row in kept_df.head(5).itertuples():
        doc = preprocess_document(row.title, row.lyrics_clean)
        lines += [
            f"## {row.doc_id} — {row.title} — {row.artist}", "",
            "**Sebelum (raw):**", "```text", truncate(row.lyrics_raw, 500), "```", "",
            "**Setelah cleaning:**", "```text", truncate(str(doc['lyrics_clean']), 500), "```", "",
            "**Setelah tokenisasi + stopword + stemming:**", "```text", truncate(str(doc['lyrics_processed']), 500), "```", "",
        ]
    path.write_text("\n".join(lines), encoding="utf-8")


def write_corpus_stats(kept_df: pd.DataFrame, path: Path) -> None:
    lengths = kept_df["lyrics_clean"].str.split().map(len)
    lines = [
        "# Statistik Korpus", "", "| Metrik | Nilai |", "|---|---:|",
        f"| Jumlah dokumen unik | {len(kept_df)} |", f"| Jumlah artis | {kept_df['artist'].nunique()} |",
        f"| Rata-rata kata per lirik | {lengths.mean():.1f} |", f"| Median kata per lirik | {lengths.median():.1f} |",
        f"| Lirik terpendek (kata) | {lengths.min()} |", f"| Lirik terpanjang (kata) | {lengths.max()} |", "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Bangun korpus bersih + laporan duplicate checking")
    parser.add_argument("--input", default=str(RAW_CSV))
    parser.add_argument("--threshold", type=float, default=0.95)
    parser.add_argument("--report-threshold", type=float, default=0.85)
    args = parser.parse_args()

    for d in (DUPLICATE_DIR, PROCESSED_DIR, REPORTS_DIR, FIGURES_DIR):
        d.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(args.input).fillna("").drop_duplicates(subset=["url"]).reset_index(drop=True)
    stats = df["lyrics_raw"].map(language_stats)
    df["id_hits"] = [s[0] for s in stats]
    df["id_ratio"] = [s[1] for s in stats]
    df["language"] = ["id" if is_indonesian(t) else "non-id" for t in df["lyrics_raw"]]
    id_df = df[df["language"] == "id"].copy().reset_index(drop=True)
    id_df.to_csv(PROCESSED_DIR / "lyrics_indonesian.csv", index=False, encoding="utf-8")

    report_df, removed_df, kept_df, hash_df = build_duplicate_report(id_df, threshold=args.threshold, report_threshold=args.report_threshold)
    report_df.to_csv(DUPLICATE_DIR / "duplicate_report.csv", index=False, encoding="utf-8")
    removed_df.to_csv(DUPLICATE_DIR / "removed_docs.csv", index=False, encoding="utf-8")
    hash_df.to_csv(DUPLICATE_DIR / "hash_manifest.csv", index=False, encoding="utf-8")

    tfidf = TfidfVectorizer(lowercase=True, ngram_range=(1, 2), min_df=1, max_features=60000, sublinear_tf=True)
    matrix = tfidf.fit_transform(kept_df["lyrics_clean"].fillna(""))
    sim = cosine_similarity(matrix)
    values = [float(sim[i, j]) for i in range(len(kept_df)) for j in range(i + 1, len(kept_df))]
    plt.figure(figsize=(8, 4.5))
    plt.hist(values, bins=40, color="#2563eb", edgecolor="white")
    plt.tight_layout()
    plt.savefig(DUPLICATE_DIR / "similarity_hist.png", dpi=160)
    plt.close()

    exact_count = int((report_df["method"] == "exact_sha256").sum()) if len(report_df) else 0
    near_count = int(((report_df["method"] == "cosine_tfidf") & (report_df["similarity"] >= args.threshold)).sum()) if len(report_df) else 0
    flagged_count = int((report_df["status"] == "flagged_review").sum()) if len(report_df) else 0
    write_summary(total_raw=len(df), total_indonesian=len(id_df), final_count=len(kept_df), exact_count=exact_count, near_count=near_count,
                  flagged_count=flagged_count, removed_count=len(removed_df), threshold=args.threshold, report_threshold=args.report_threshold,
                  top_pairs=report_df, path=DUPLICATE_DIR / "duplicate_summary.md")

    clean_rows, processed_rows = [], []
    for row in kept_df.itertuples():
        doc = preprocess_document(row.title, row.lyrics_clean)
        clean_rows.append({"doc_id": row.doc_id, "title": row.title, "artist": row.artist, "lyrics_clean": doc["lyrics_clean"], "url": row.url, "source": row.source, "crawled_at": row.crawled_at, "content_hash": row.content_hash, "word_count": len(str(doc["lyrics_clean"]).split())})
        processed_rows.append({"doc_id": row.doc_id, "title": row.title, "artist": row.artist, "title_processed": doc["title_processed"], "lyrics_processed": doc["lyrics_processed"], "token_count": doc["token_count"], "url": row.url})
    pd.DataFrame(clean_rows).to_csv(CLEAN_CSV, index=False, encoding="utf-8")
    proc_df = pd.DataFrame(processed_rows)
    proc_df.to_csv(PREPROCESSED_CSV, index=False, encoding="utf-8")
    with PREPROCESSED_JSONL.open("w", encoding="utf-8") as fh:
        for row in proc_df.to_dict(orient="records"):
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    write_preprocessing_examples(kept_df, REPORTS_DIR / "preprocessing_examples.md")
    write_corpus_stats(pd.DataFrame(clean_rows), REPORTS_DIR / "corpus_stats.md")
    print(f"[done] clean={len(clean_rows)} preprocessed={len(processed_rows)}")


if __name__ == "__main__":
    main()