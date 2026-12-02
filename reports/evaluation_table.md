# Hasil Evaluasi

Jumlah query: 12  
Metrik: Precision@10, Recall@10, F1@10, MAP@10  
Qrels: relevance judgment 0/1 berdasarkan isi dokumen.

## Tabel perbandingan

| Konfigurasi | P@10 | R@10 | F1@10 | MAP@10 |
|---|---:|---:|---:|---:|
| BM25 — baseline StandardAnalyzer | 0.3750 | 0.5902 | 0.4256 | 0.3352 |
| BM25 — custom preprocessing | 0.4667 | 0.7160 | 0.5286 | 0.4702 |
| LM Dirichlet — custom preprocessing | 0.4000 | 0.6387 | 0.4582 | 0.4599 |

## Tabel per query

| Query | Konfigurasi | P@10 | R@10 | F1@10 | AP@10 |
|---|---|---:|---:|---:|---:|
| Q01 — cinta yang tulus | bm25_baseline | 0.4000 | 0.3636 | 0.3810 | 0.2126 |
| Q01 — cinta yang tulus | bm25_custom | 0.7000 | 0.6364 | 0.6667 | 0.5265 |
| Q01 — cinta yang tulus | lm_custom | 0.8000 | 0.7273 | 0.7619 | 0.6595 |
| Q02 — rindu kepada ibu | bm25_baseline | 0.4000 | 0.8000 | 0.5333 | 0.5000 |
| Q02 — rindu kepada ibu | bm25_custom | 0.4000 | 0.8000 | 0.5333 | 0.6000 |
| Q02 — rindu kepada ibu | lm_custom | 0.4000 | 0.8000 | 0.5333 | 0.5333 |
| Q03 — patah hati karena ditinggal kekasih | bm25_baseline | 0.3000 | 0.3333 | 0.3158 | 0.1012 |
| Q03 — patah hati karena ditinggal kekasih | bm25_custom | 0.4000 | 0.4444 | 0.4211 | 0.1456 |
| Q03 — patah hati karena ditinggal kekasih | lm_custom | 0.3000 | 0.3333 | 0.3158 | 0.1402 |
| Q04 — persahabatan sejati | bm25_baseline | 0.2000 | 0.5000 | 0.2857 | 0.3750 |
| Q04 — persahabatan sejati | bm25_custom | 0.3000 | 0.7500 | 0.4286 | 0.6875 |
| Q04 — persahabatan sejati | lm_custom | 0.3000 | 0.7500 | 0.4286 | 0.6042 |
| Q05 — perjuangan hidup dan harapan | bm25_baseline | 0.9000 | 0.6923 | 0.7826 | 0.5824 |
| Q05 — perjuangan hidup dan harapan | bm25_custom | 0.6000 | 0.4615 | 0.5217 | 0.4139 |
| Q05 — perjuangan hidup dan harapan | lm_custom | 0.4000 | 0.3077 | 0.3478 | 0.2055 |
| Q06 — hujan di malam hari | bm25_baseline | 0.4000 | 0.8000 | 0.5333 | 0.3106 |
| Q06 — hujan di malam hari | bm25_custom | 0.4000 | 0.8000 | 0.5333 | 0.2455 |
| Q06 — hujan di malam hari | lm_custom | 0.4000 | 0.8000 | 0.5333 | 0.4222 |
| Q07 — tanah air Indonesia | bm25_baseline | 0.3000 | 0.6000 | 0.4000 | 0.4200 |
| Q07 — tanah air Indonesia | bm25_custom | 0.5000 | 1.0000 | 0.6667 | 0.7644 |
| Q07 — tanah air Indonesia | lm_custom | 0.5000 | 1.0000 | 0.6667 | 0.8111 |
| Q08 — syukur kepada Tuhan | bm25_baseline | 0.5000 | 0.6250 | 0.5556 | 0.4715 |
| Q08 — syukur kepada Tuhan | bm25_custom | 0.4000 | 0.5000 | 0.4444 | 0.3875 |
| Q08 — syukur kepada Tuhan | lm_custom | 0.4000 | 0.5000 | 0.4444 | 0.2583 |
| Q09 — kenangan masa kecil | bm25_baseline | 0.1000 | 1.0000 | 0.1818 | 0.1667 |
| Q09 — kenangan masa kecil | bm25_custom | 0.1000 | 1.0000 | 0.1818 | 0.2000 |
| Q09 — kenangan masa kecil | lm_custom | 0.1000 | 1.0000 | 0.1818 | 1.0000 |
| Q10 — mimpi dan cita-cita | bm25_baseline | 0.4000 | 0.6667 | 0.5000 | 0.3881 |
| Q10 — mimpi dan cita-cita | bm25_custom | 0.4000 | 0.6667 | 0.5000 | 0.3792 |
| Q10 — mimpi dan cita-cita | lm_custom | 0.4000 | 0.6667 | 0.5000 | 0.3435 |
| Q11 — kesepian dan sendiri | bm25_baseline | 0.3000 | 0.2727 | 0.2857 | 0.2727 |
| Q11 — kesepian dan sendiri | bm25_custom | 0.9000 | 0.8182 | 0.8571 | 0.8182 |
| Q11 — kesepian dan sendiri | lm_custom | 0.7000 | 0.6364 | 0.6667 | 0.5266 |
| Q12 — cinta tak sampai | bm25_baseline | 0.3000 | 0.4286 | 0.3529 | 0.2214 |
| Q12 — cinta tak sampai | bm25_custom | 0.5000 | 0.7143 | 0.5882 | 0.4742 |
| Q12 — cinta tak sampai | lm_custom | 0.1000 | 0.1429 | 0.1176 | 0.0143 |
