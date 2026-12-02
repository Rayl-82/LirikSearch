"""Evaluasi IR: metrik dan runner evaluasi."""
from __future__ import annotations

import argparse
from typing import Iterable

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from src.config import FIGURES_DIR, QRELS_DIR, REPORTS_DIR
from src.search import CONFIGS, search


def precision_at_k(ranked: list[str], qrels: dict[str, int], k: int = 10) -> float:
    if k <= 0:
        return 0.0
    return sum(1 for d in ranked[:k] if qrels.get(d, 0) == 1) / k


def recall_at_k(ranked: list[str], qrels: dict[str, int], k: int = 10) -> float:
    total = sum(1 for v in qrels.values() if v == 1)
    if total == 0:
        return 0.0
    return sum(1 for d in ranked[:k] if qrels.get(d, 0) == 1) / total


def f1_at_k(ranked: list[str], qrels: dict[str, int], k: int = 10) -> float:
    p, r = precision_at_k(ranked, qrels, k), recall_at_k(ranked, qrels, k)
    return 0.0 if p + r == 0 else 2 * p * r / (p + r)


def average_precision(ranked: list[str], qrels: dict[str, int], k: int = 10) -> float:
    total = sum(1 for v in qrels.values() if v == 1)
    if total == 0:
        return 0.0
    hits, s = 0, 0.0
    for rank, doc_id in enumerate(ranked[:k], start=1):
        if qrels.get(doc_id, 0) == 1:
            hits += 1
            s += hits / rank
    return s / total


def evaluate_ranking(ranked: list[str], qrels: dict[str, int], *, k: int = 10) -> dict[str, float]:
    return {
        f"P@{k}": precision_at_k(ranked, qrels, k),
        f"R@{k}": recall_at_k(ranked, qrels, k),
        f"F1@{k}": f1_at_k(ranked, qrels, k),
        f"AP@{k}": average_precision(ranked, qrels, k),
    }


def mean(values: Iterable[float]) -> float:
    values = list(values)
    return sum(values) / len(values) if values else 0.0


def main() -> None:
    parser = argparse.ArgumentParser(description="Jalankan evaluasi retrieval")
    parser.add_argument("--k", type=int, default=10)
    parser.add_argument("--qrels", default=str(QRELS_DIR / "qrels.csv"))
    args = parser.parse_args()

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    queries = pd.read_csv(QRELS_DIR / "queries.csv")
    qrels_df = pd.read_csv(args.qrels)
    qrels_by_query = {str(qid): {str(r.doc_id): int(r.relevance) for r in g.itertuples()} for qid, g in qrels_df.groupby("query_id")}

    result_rows, ranking_rows = [], []
    for query in queries.itertuples():
        query_id = str(query.query_id)
        qrels = qrels_by_query.get(query_id, {})
        for config, cfg in CONFIGS.items():
            response = search(query.query, config=config, top_k=args.k)
            ranked = [item["doc_id"] for item in response["results"]]
            metrics = evaluate_ranking(ranked, qrels, k=args.k)
            result_rows.append({"query_id": query_id, "query": query.query, "config": config, "config_label": cfg["label"], "num_relevant": sum(1 for v in qrels.values() if v == 1), **metrics})
            for rank, item in enumerate(response["results"], start=1):
                ranking_rows.append({"query_id": query_id, "query": query.query, "config": config, "rank": rank, "doc_id": item["doc_id"], "title": item["title"], "artist": item["artist"], "score": item["score"], "relevance": qrels.get(item["doc_id"], 0), "url": item["url"]})

    results_df = pd.DataFrame(result_rows)
    pd.DataFrame(ranking_rows).to_csv(REPORTS_DIR / "evaluation_rankings.csv", index=False, encoding="utf-8")
    results_df.to_csv(REPORTS_DIR / "evaluation_results.csv", index=False, encoding="utf-8")

    metric_cols = [f"P@{args.k}", f"R@{args.k}", f"F1@{args.k}", f"AP@{args.k}"]
    summary = results_df.groupby(["config", "config_label"])[metric_cols].mean().reset_index().rename(columns={f"AP@{args.k}": f"MAP@{args.k}"})
    summary.to_csv(REPORTS_DIR / "evaluation_summary.csv", index=False, encoding="utf-8")

    lines = [
        "# Hasil Evaluasi", "", f"Jumlah query: {len(queries)}  ",
        f"Metrik: Precision@{args.k}, Recall@{args.k}, F1@{args.k}, MAP@{args.k}  ",
        "Qrels: relevance judgment 0/1 berdasarkan isi dokumen.", "",
        "## Tabel perbandingan", "", "| Konfigurasi | P@10 | R@10 | F1@10 | MAP@10 |", "|---|---:|---:|---:|---:|",
    ]
    for _, row in summary.iterrows():
        lines.append(f"| {row['config_label']} | {row[f'P@{args.k}']:.4f} | {row[f'R@{args.k}']:.4f} | {row[f'F1@{args.k}']:.4f} | {row[f'MAP@{args.k}']:.4f} |")
    lines += ["", "## Tabel per query", "", "| Query | Konfigurasi | P@10 | R@10 | F1@10 | AP@10 |", "|---|---|---:|---:|---:|---:|"]
    for _, row in results_df.sort_values(["query_id", "config"]).iterrows():
        lines.append(f"| {row['query_id']} — {row['query']} | {row['config']} | {row[f'P@{args.k}']:.4f} | {row[f'R@{args.k}']:.4f} | {row[f'F1@{args.k}']:.4f} | {row[f'AP@{args.k}']:.4f} |")
    (REPORTS_DIR / "evaluation_table.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    plot_cols = [f"P@{args.k}", f"R@{args.k}", f"F1@{args.k}", f"MAP@{args.k}"]
    ax = summary.set_index("config_label")[plot_cols].plot(kind="bar", figsize=(10, 5.2))
    ax.set_ylim(0, 1)
    ax.set_title("Perbandingan Kinerja Retrieval")
    plt.xticks(rotation=12, ha="right")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "metrics_bar.png", dpi=160)
    plt.close()
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()