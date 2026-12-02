# Laporan Duplicate Checking

## Metode

- **Exact duplicate**: SHA-256 dari teks lirik yang sudah dinormalisasi.
- **Near-duplicate**: cosine similarity TF-IDF (unigram + bigram, sublinear tf).
- **Threshold hapus**: `>= 0.95`.
- **Threshold review**: `0.85 – 0.95` (tidak dihapus, dilaporkan).
- **Strategi keep**: dokumen dengan teks lirik terpanjang dipertahankan.

## Ringkasan

| Tahap | Jumlah |
|---|---:|
| Dokumen crawl mentah | 720 |
| Lolos filter bahasa Indonesia | 662 |
| Duplikat exact (SHA-256) | 0 |
| Pasangan near-duplicate >= 0.95 | 7 |
| Pasangan similarity 0.85–0.95 (review) | 8 |
| Dokumen duplikat dihapus | 7 |
| **Dokumen unik final** | **655** |
| Duplicate rate | 1.1% |

## Contoh pasangan duplikat

| Pair | Dokumen 1 | Dokumen 2 | Similarity | Status |
|---|---|---|---:|---|
| D-0001 | KL-0018 — Single Teh Hijau | KL-0064 — Teh Hijau | 0.9972 | removed |
| D-0002 | KL-0237 — Aku Tak Sanggup Lagi | KL-0328 — Atsl | 0.9908 | removed |
| D-0003 | KL-0055 — Saat Terahir | KL-0147 — Saat Terakhir | 0.9854 | removed |
| D-0004 | KL-0097 — Baik Burukmu | KL-0143 — Baik dan Burukmu | 0.9737 | removed |
| D-0005 | KL-0155 — Menunggu Kamu (Ost Jelita Sejuba) | KL-0200 — Menunggu Kamu | 0.9661 | removed |
| D-0006 | KL-0128 — Tim3 Traveller | KL-0620 — Ada-Ada Aja | 0.9637 | removed |
| D-0007 | KL-0121 — Sebuah Lagu (From "ralph Breaks the Internet"… | KL-0257 — Sebuah Lagu | 0.9588 | removed |
| D-0008 | KL-0184 — Film Favorit | KL-0229 — Film Favoritmu | 0.9179 | flagged_review |
| D-0009 | KL-0048 — Kangen (Ku Akan Datang) | KL-0322 — Kangen | 0.9128 | flagged_review |
| D-0010 | KL-0531 — Bungsu | KL-0702 — Sulung | 0.9032 | flagged_review |

## Bukti audit

- `hash_manifest.csv` — SHA-256 seluruh dokumen.
- `duplicate_report.csv` — seluruh pasangan di atas threshold review.
- `removed_docs.csv` — mapping dokumen yang dihapus ke dokumen yang dipertahankan.
- `similarity_hist.png` — distribusi similarity.
- `lyrics_raw.csv` tetap menyimpan seluruh dokumen (termasuk duplikat) agar dapat diaudit.
