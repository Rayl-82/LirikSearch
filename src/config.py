"""Konfigurasi global project search engine lirik lagu Indonesia."""
from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
DUPLICATE_DIR = DATA_DIR / "duplicates"
QRELS_DIR = DATA_DIR / "qrels"
REPORTS_DIR = BASE_DIR / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"

RAW_CSV = RAW_DIR / "lyrics_raw.csv"
CRAWL_LOG = RAW_DIR / "crawl_log.csv"
CLEAN_CSV = PROCESSED_DIR / "lyrics_clean.csv"
PREPROCESSED_CSV = PROCESSED_DIR / "lyrics_preprocessed.csv"
PREPROCESSED_JSONL = PROCESSED_DIR / "lyrics_preprocessed.jsonl"

ES_URL = os.getenv("ES_URL", "http://localhost:9200")
INDEX_CUSTOM_BM25 = "lirik_custom_bm25"
INDEX_CUSTOM_LM = "lirik_custom_lm"
INDEX_BASELINE = "lirik_baseline_bm25"

BM25_K1 = 1.2
BM25_B = 0.75
LM_MU = 2000

CRAWL_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
)

SEED_ARTISTS = [
    "sheila-on-7", "dewa-19", "iwan-fals", "padi", "ungu", "slank", "jamrud",
    "wali-band", "st-12", "repvblik", "armada", "nidji", "d-masiv", "geisha",
    "peterpan", "noah", "anji", "tulus", "raisa", "andmesh", "virgoun",
    "mahalini", "tiara-andini", "lyodra", "bernadya", "nadhif-basalamah",
    "fiersa-besari", "fourtwnty", "payung-teduh", "efek-rumah-kaca", "feast",
    "hindia", "pamungkas", "ardhito-pramono", "kunto-aji", "isyana-sarasvati",
    "rossa", "krisdayanti", "chrisye", "ebiet-g-ade", "rhoma-irama",
    "ayu-ting-ting", "via-vallen", "nella-kharisma", "happy-asmara", "denny-caknan",
]

BOILERPLATE_PATTERNS = [
    r"^advertisement$", r"^share$", r"^back to:\s*reff$", r"^reff\s*:?$",
    r"^chorus\s*:?$", r"^intro\s*:?$", r"^outro\s*:?$", r"^interlude\s*:?$",
    r"^verse\s*\d*\s*:?$", r"^bridge\s*:?$", r"^selengkapnya$", r"^baca juga$",
    r"^lirik lagu .+$", r"^trending$", r"^rekomendasi$",
]