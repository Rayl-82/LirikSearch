# LirikSearch — Search Engine Lirik Lagu Indonesia

Project UAS Praktikum Penelusuran Informasi, kategori **Lirik Lagu Indonesia**.

## Anggota Kelompok

| Nama | NIM | 
|---|---|---|
| Rahiqul Munadhil | 2408107010049 | 
| Niswatul 'Azimah | 2408107010003 | 
| M. Nuril Alam | 2408107010081 |
| Ar Raudhatul Putri Muhida | 2408107010082 | 

## Deskripsi Project

Sistem search engine lirik lagu Indonesia yang dibangun dari crawling mandiri `lirik.kapanlagi.com`. Sistem melakukan preprocessing kustom, indexing dengan Elasticsearch/Lucene, membandingkan BM25 dan LM Dirichlet terhadap baseline StandardAnalyzer, serta menyediakan query expansion sinonim, Rocchio relevance feedback, evaluasi IR, dan UI Streamlit.

## Ringkasan

- **Sumber korpus**: `lirik.kapanlagi.com` (crawling mandiri)
- **Korpus**: 720 raw, 662 lolos filter bahasa Indonesia, 655 dokumen unik final
- **IR Library**: Elasticsearch 8.x (Lucene)
- **Model retrieval**: BM25 custom, LM Dirichlet custom, BM25 baseline StandardAnalyzer
- **Fitur**: custom preprocessing, query expansion sinonim (34 grup), Rocchio relevance feedback, evaluasi P@10/R@10/F1@10/MAP@10, UI Streamlit

> Catatan: instruksi tugas memperbolehkan indexing dengan **Elasticsearch atau PyLucene**. Project ini memakai **Elasticsearch 8.x berbasis Lucene**, jadi tidak perlu install PyLucene terpisah.

## Struktur Folder

```text
lirik-search-engine-2.0/
├── data/
│   ├── raw/
│   │   ├── lyrics_raw.csv
│   │   └── crawl_log.csv
│   ├── processed/
│   │   ├── lyrics_clean.csv
│   │   └── lyrics_preprocessed.csv
│   ├── duplicates/
│   │   ├── duplicate_report.csv
│   │   ├── removed_docs.csv
│   │   └── duplicate_summary.md
│   └── qrels/
│       ├── queries.csv
│       └── qrels.csv
├── reports/
│   ├── preprocessing_examples.md
│   ├── posting_list_demo.md
│   ├── query_expansion_demo.md
│   ├── rocchio_demo.md
│   └── evaluation_table.md
├── src/
│   ├── config.py              # konfigurasi path/index/model
│   ├── crawl.py               # crawling Kapanlagi
│   ├── dedupe.py              # filter bahasa + duplicate checking + korpus bersih
│   ├── preprocess.py          # stopwords, sinonim, pipeline preprocessing
│   ├── index_es.py            # client ES, create index, indexing
│   ├── search.py              # BM25, LM Dirichlet, baseline, expansion, Rocchio
│   ├── evaluate.py            # metrik & evaluasi
│   └── app.py                 # Streamlit UI
├── requirements.txt
├── README.md
└── .gitignore
```

## Dependencies

Dependencies tercantum di `requirements.txt`:

- `elasticsearch==8.15.1`
- `pandas==2.3.3`
- `numpy==2.2.6`
- `scikit-learn==1.7.2`
- `matplotlib==3.10.6`
- `requests==2.32.5`
- `beautifulsoup4==4.14.2`
- `streamlit==1.57.0`
- `Sastrawi==1.0.1`
- `python-dotenv==1.1.1`

Kebutuhan eksternal:

- Python 3.11–3.13 disarankan
- Elasticsearch 8.x lokal atau remote
- Windows/macOS/Linux

## Instalasi

Jalankan dari **root folder repository** (folder yang berisi `README.md`, `requirements.txt`, `src/`, dan `data/`).

### Windows — CMD

```bat
cd path\ke\lirik-search-engine-2.0
python -m venv .venv
.\.venv\Scripts\activate.bat
pip install -r requirements.txt
```

### Windows — PowerShell

```powershell
cd path\ke\lirik-search-engine-2.0
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Jika `Activate.ps1` diblokir:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

## Menjalankan Elasticsearch / Lucene Backend

Project ini memakai **Elasticsearch 8.x** sebagai backend indexing berbasis Lucene. Pastikan Elasticsearch berjalan sebelum indexing, evaluasi, atau menjalankan UI.

### Opsi 1 — Docker

```bat
docker run -d --name es-lirik -p 9200:9200 -e "discovery.type=single-node" -e "xpack.security.enabled=false" docker.elastic.co/elasticsearch/elasticsearch:8.15.1
```

### Opsi 2 — Manual Windows

Download dan extract Elasticsearch 8.15.1, lalu jalankan di terminal terpisah:

```bat
set ES_JAVA_OPTS=-Xms512m -Xmx512m
C:\path\ke\elasticsearch-8.15.1\bin\elasticsearch.bat -E discovery.type=single-node -E xpack.security.enabled=false
```

Biarkan terminal Elasticsearch tetap terbuka selama demo.

### Cek Elasticsearch

```bat
curl http://localhost:9200
```

Kalau muncul JSON dengan `"tagline" : "You Know, for Search"`, Elasticsearch sudah siap.

### URL Elasticsearch

Default aplikasi memakai `http://localhost:9200`. Jika memakai URL lain, set environment variable `ES_URL`.

**CMD:**

```bat
set ES_URL=http://localhost:9200
```

**PowerShell:**

```powershell
$env:ES_URL = "http://localhost:9200"
```

## Cara Menjalankan Search Engine

> Jika data `raw/`, `processed/`, dan `qrels/` sudah ada, langkah crawling dan dedupe bisa dilewati.

### Pipeline Lengkap — CMD

```bat
:: 1. Masuk ke root folder repository
cd path\ke\lirik-search-engine-2.0

:: 2. Aktifkan virtual environment
.\.venv\Scripts\activate.bat

:: 3. Crawling data lirik (opsional)
python -m src.crawl --max-docs 720

:: 4. Dedupe + preprocessing (opsional)
python -m src.dedupe

:: 5. Buat index dan indexing ke Elasticsearch
python -m src.index_es --recreate

:: 6. Jalankan evaluasi
python -m src.evaluate

:: 7. Jalankan UI Streamlit
streamlit run src/app.py
```

### Pipeline Lengkap — PowerShell

```powershell
cd path\ke\lirik-search-engine-2.0
.\.venv\Scripts\Activate.ps1
python -m src.crawl --max-docs 720
python -m src.dedupe
python -m src.index_es --recreate
python -m src.evaluate
streamlit run src/app.py
```

Buka URL yang muncul di terminal, biasanya:

```text
http://localhost:8501
```

## Cara Demo Singkat

Jalankan dari root folder repository dengan venv aktif dan Elasticsearch sudah hidup:

```bat
python -m src.index_es --recreate
python -m src.evaluate
streamlit run src/app.py
```

Di UI:
1. Pilih model retrieval: **BM25 custom**, **LM Dirichlet custom**, atau **Baseline**.
2. Masukkan query pada kolom pencarian.
3. Aktifkan **Query expansion** untuk melihat penambahan sinonim.
4. Centang dokumen relevan lalu klik **Terapkan Rocchio** pada index custom.
5. Buka tab **Evaluasi** untuk melihat metrik.

## Contoh Query dan Hasil

| Query | Contoh hasil / catatan |
|---|---|
| `cinta yang tulus` | Tulus — Dory Harsa; lagu-lagu bertema cinta/tulus |
| `rindu kepada ibu` | lagu bertema rindu & ibu; expansion `rindu → damba, kangen`, `ibu → bunda, emak, mama` |
| `patah hati karena ditinggal kekasih` | lagu bertema patah hati, ditinggal, dan kasih/cinta |
| `hujan di malam hari` | lagu bertema hujan dan malam |
| `syukur kepada Tuhan` | lagu bertema syukur dan Tuhan |

Contoh tampilan hasil pada UI:

```text
1. Tulus — Dory Harsa
   score 18.4231
   snippet: "... cinta yang tulus ..."
   sumber: lirik.kapanlagi.com/...

2. Cinta Ini Untukmu — Uki
   score 16.8912
   snippet: "... cinta ... tulus ..."
   sumber: lirik.kapanlagi.com/...
```

Nilai score dapat berbeda tergantung model retrieval dan konfigurasi index yang dipilih.

## Hasil Evaluasi Ringkas

Ringkasan dari `reports/evaluation_table.md`:

| Konfigurasi | P@10 | R@10 | F1@10 | MAP@10 |
|---|---:|---:|---:|---:|
| BM25 baseline StandardAnalyzer | 0.3750 | 0.5902 | 0.4256 | 0.3352 |
| BM25 custom preprocessing | 0.4667 | 0.7160 | 0.5286 | 0.4702 |
| LM Dirichlet custom preprocessing | 0.4000 | 0.6387 | 0.4582 | 0.4599 |

BM25 dengan preprocessing kustom memberikan hasil terbaik pada empat metrik yang diukur.

## Catatan Qrels

`data/qrels/qrels.csv` berisi relevance judgment 0/1 berdasarkan isi dokumen. Sebelum pengumpulan final, pastikan qrels sudah diverifikasi manual oleh anggota kelompok. Setelah verifikasi, jalankan ulang:

```bat
python -m src.evaluate
```

Jangan menjalankan ulang script pembuatan draft qrels setelah verifikasi manual.

## Deliverables

- Korpus raw dan processed terpisah
- Bukti duplicate checking
- Preprocessing custom: cleaning, stopword domain, stemming Sastrawi
- Backend Elasticsearch 8.x berbasis Lucene
- 3 konfigurasi index: BM25 custom, LM Dirichlet custom, baseline StandardAnalyzer
- Query expansion sinonim + Rocchio relevance feedback
- Evaluasi P@10, R@10, F1@10, MAP@10
- UI Streamlit dengan model, query, hasil, score, snippet, dan sumber
