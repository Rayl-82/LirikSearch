"""Preprocessing kustom untuk korpus lirik lagu Indonesia.

Menggabungkan: stopwords, kamus sinonim, dan pipeline cleaning/tokenisasi/stemming.
Pipeline dipakai identik untuk indexing dan query.
"""
from __future__ import annotations

import html
import re
import unicodedata
from functools import lru_cache

from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory

# ---------------------------------------------------------------------------
# Stopwords
# ---------------------------------------------------------------------------
SASTRAWI_STOPWORDS = set(StopWordRemoverFactory().get_stop_words())

NEGATION_WHITELIST = {"tidak", "tak", "bukan", "jangan", "tanpa", "belum"}
DOMAIN_KEEP_WHITELIST = {"sampai", "kembali"}
KEEP_WHITELIST = NEGATION_WHITELIST | DOMAIN_KEEP_WHITELIST

DOMAIN_STOPWORDS = {
    "lirik", "lagu", "musik", "music", "artis", "artist", "album", "single",
    "official", "video", "klip", "audio", "lyric", "lyrics", "feat", "ft", "ost",
    "soundtrack", "share", "advertisement", "iklan", "baca", "juga", "selengkapnya",
    "trending", "rekomendasi", "kapanlagi", "com", "www", "http", "https",
    "intro", "interlude", "verse", "chorus", "reff", "refrain", "bridge", "outro",
    "hook", "pre", "back", "to", "tutorial", "instrumental", "solo",
    "uh", "uhh", "uhhh", "ooh", "oh", "ah", "eh", "hm", "hmm", "woo", "whoa",
    "yeah", "yah", "ya", "duh", "wah", "lala", "lalala", "na", "tu", "tutu",
    "tuu", "da", "dada", "dam", "dum", "hu", "huu", "ha", "haha", "he", "hehe", "wow",
}

STOPWORDS = (SASTRAWI_STOPWORDS | DOMAIN_STOPWORDS) - KEEP_WHITELIST

DOMAIN_KEYWORDS = {
    "cinta", "kasih", "sayang", "rindu", "kangen", "hati", "sedih", "pilu",
    "senang", "bahagia", "sahabat", "kawan", "teman", "ibu", "ayah", "mama",
    "papa", "tuhan", "allah", "hujan", "malam", "bintang", "mimpi", "harapan",
    "tanah", "air", "indonesia", "perjuangan", "kenangan", "kesepian", "sendiri",
    "maaf", "patah", "putus", "pisah",
}

# ---------------------------------------------------------------------------
# Synonyms
# ---------------------------------------------------------------------------
SYNONYM_GROUPS: list[list[str]] = [
    ["cinta", "kasih", "sayang"],
    ["rindu", "kangen", "damba"],
    ["hati", "kalbu", "sanubari"],
    ["sedih", "pilu", "sendu", "murung"],
    ["bahagia", "senang", "gembira", "riang"],
    ["sahabat", "kawan", "teman"],
    ["putus", "pisah", "berpisah"],
    ["mimpi", "angan", "impian"],
    ["bintang", "gemintang"],
    ["dunia", "jagad", "bumi"],
    ["ibu", "mama", "emak", "bunda"],
    ["ayah", "papa", "bapak"],
    ["hujan", "gerimis"],
    ["sendiri", "sepi", "sunyi"],
    ["maaf", "ampun"],
    ["tuhan", "gusti", "allah"],
    ["waktu", "masa", "zaman"],
    ["abadi", "kekal", "langgeng"],
    ["cahaya", "sinar", "nur"],
    ["kembali", "pulang"],
    ["kampung", "desa", "dusun"],
    ["lagu", "nyanyian", "tembang"],
    ["kenangan", "memori"],
    ["harapan", "asa"],
    ["senyum", "tawa"],
    ["peluk", "dekap"],
    ["janji", "ikrar"],
    ["dusta", "bohong"],
    ["indah", "cantik", "elok"],
    ["kuat", "tegar", "kokoh"],
    ["bebas", "lepas", "merdeka"],
    ["api", "bara", "nyala"],
    ["bunga", "puspa"],
    ["wangi", "harum", "semerbak"],
]


def build_synonym_map() -> dict[str, set[str]]:
    mapping: dict[str, set[str]] = {}
    for group in SYNONYM_GROUPS:
        for term in group:
            mapping.setdefault(term, set()).update(set(group) - {term})
    return mapping


SYNONYM_MAP = build_synonym_map()

# ---------------------------------------------------------------------------
# Pipeline
# ---------------------------------------------------------------------------
STEMMER = StemmerFactory().create_stemmer()

CHORD_TOKEN_RE = re.compile(
    r"^[A-G](?:#|b)?(?:m|maj|min|dim|aug|sus|add)?\d*(?:/[A-G](?:#|b)?)?$"
)
SECTION_RE = re.compile(
    r"^\s*[\[\(]?\s*(intro|interlude|verse|chorus|reff|refrain|bridge|outro|hook|"
    r"pre[- ]?chorus|solo|instrumental|musik|tutorial)\b[^\]\)]*[\]\)]?\s*:?\s*"
    r"(\(?\d+\s*x\)?)?\s*$",
    re.IGNORECASE,
)
BOILERPLATE_RE = re.compile(
    r"^\s*(advertisement|share|trending|rekomendasi|selengkapnya|baca juga|"
    r"simak juga|lihat juga|scroll|subscribe|follow|copyright|hak cipta|"
    r"artist|artis|album|judul|title|penyanyi|chord|kunci gitar)\s*:?.*$",
    re.IGNORECASE,
)
METADATA_LINE_RE = re.compile(
    r"^\s*(lirik\s+(lagu\s+)?[^|]{1,80}\s*[-|]\s*.+|lirik lagu .+)\s*$",
    re.IGNORECASE,
)
REPEAT_MARK_RE = re.compile(r"^\s*[\(\[]?\s*\d+\s*[x×]\s*[\)\]]?\s*$", re.IGNORECASE)

ELISION_PATTERNS = [
    (r"\btakkan\b", "tidak akan"),
    (r"\b(tak|gak|ga|nggak|ngga|enggak)\b", "tidak"),
    (r"\b(t['’]?lah|k['’]?lah)\b", "telah"),
    (r"\b(udah|dah)\b", "sudah"),
    (r"\b(aja|ajah)\b", "saja"),
    (r"\b(bgt)\b", "banget"),
    (r"\b(sy)\b", "saya"),
    (r"\b(dgn)\b", "dengan"),
    (r"\b(yg)\b", "yang"),
    (r"\b(tdk)\b", "tidak"),
    (r"\b(utk|tuk)\b", "untuk"),
    (r"\b(krn)\b", "karena"),
    (r"\b(sdh)\b", "sudah"),
    (r"\b(blm)\b", "belum"),
    (r"\b(jd)\b", "jadi"),
    (r"\b(org)\b", "orang"),
    (r"\b(skrg)\b", "sekarang"),
    (r"\b(sm)\b", "sama"),
    (r"\b(tp)\b", "tapi"),
    (r"\b(bkn)\b", "bukan"),
    (r"\b(jgn)\b", "jangan"),
    (r"\b(kau)\b", "kamu"),
    (r"\b(ku)\b", "aku"),
    (r"\b(mu)\b", "kamu"),
]
ELISION_RES = [(re.compile(p, re.IGNORECASE), repl) for p, repl in ELISION_PATTERNS]

TOKEN_RE = re.compile(r"[a-z]+")
CHORD_INLINE_RE = re.compile(
    r"[\[\(]\s*[A-G](?:#|b)?(?:m|maj|min|dim|aug|sus|add)?\d*(?:/[A-G](?:#|b)?)?\s*[\]\)]"
)


def _is_chord_line(line: str) -> bool:
    tokens = line.replace("|", " ").split()
    if not tokens or len(tokens) > 14:
        return False
    chord_count = sum(1 for token in tokens if CHORD_TOKEN_RE.fullmatch(token))
    return chord_count > 0 and chord_count / len(tokens) >= 0.6


def _strip_inline_chords(line: str) -> str:
    line = CHORD_INLINE_RE.sub(" ", line)
    line = re.sub(r"\b[A-G](?:#|b)?(?:m|maj|min|dim|aug|sus|add)?\d*(?:/[A-G](?:#|b)?)?\b", " ", line)
    return line


def clean_text(raw: str) -> str:
    """Membersihkan teks lirik tanpa stemming/stopword removal."""
    text = html.unescape(raw or "")
    text = unicodedata.normalize("NFKC", text)
    text = (
        text.replace("\u00a0", " ")
        .replace("\u200b", "")
        .replace("\ufeff", "")
        .replace("’", "'")
        .replace("‘", "'")
        .replace("“", '"')
        .replace("”", '"')
    )
    text = re.sub(r"https?://\S+|www\.\S+", " ", text, flags=re.IGNORECASE)
    text = re.sub(r"[@#]\w+", " ", text)
    text = re.sub(r"[\U0001F000-\U0001FAFF\u2600-\u27BF]", " ", text)

    cleaned_lines: list[str] = []
    previous_norm = ""
    for raw_line in text.splitlines():
        line = raw_line.replace("\t", " ").strip()
        line = re.sub(r"\s+", " ", line)
        if not line:
            continue
        if SECTION_RE.match(line) or REPEAT_MARK_RE.match(line):
            continue
        if BOILERPLATE_RE.match(line) or METADATA_LINE_RE.match(line):
            continue
        if _is_chord_line(line):
            continue
        line = _strip_inline_chords(line)
        line = re.sub(r"\s+", " ", line).strip()
        if not line or not re.search(r"[A-Za-z]", line):
            continue
        norm = re.sub(r"[^a-z0-9]+", "", line.lower())
        if not norm or norm == previous_norm:
            continue
        cleaned_lines.append(line)
        previous_norm = norm

    return "\n".join(cleaned_lines).strip()


def _normalize_token(token: str) -> str:
    token = re.sub(r"(.)\1{2,}", r"\1", token)
    return token


def preprocess_tokens(text: str, *, keep_domain_keywords: bool = False) -> list[str]:
    """Tokenisasi + stopword removal + stemming."""
    cleaned = clean_text(text).lower()
    for pattern, replacement in ELISION_RES:
        cleaned = pattern.sub(replacement, cleaned)

    tokens = TOKEN_RE.findall(cleaned)
    result: list[str] = []
    for token in tokens:
        token = _normalize_token(token)
        if len(token) < 2 or token.isdigit():
            continue
        if token in STOPWORDS and not (keep_domain_keywords and token in DOMAIN_STOPWORDS):
            continue
        stemmed = STEMMER.stem(token)
        for part in stemmed.split():
            part = _normalize_token(part)
            if len(part) < 2 or part.isdigit() or part in STOPWORDS:
                continue
            result.append(part)
    return result


def preprocess_text(text: str) -> str:
    return " ".join(preprocess_tokens(text))


@lru_cache(maxsize=4096)
def preprocess_query(query: str) -> str:
    return preprocess_text(query)


def preprocess_title(title: str) -> str:
    return preprocess_text(title)


def preprocess_document(title: str, lyrics: str) -> dict[str, object]:
    title_clean = clean_text(title)
    lyrics_clean = clean_text(lyrics)
    title_tokens = preprocess_tokens(title_clean)
    lyrics_tokens = preprocess_tokens(lyrics_clean)
    return {
        "title_clean": title_clean,
        "lyrics_clean": lyrics_clean,
        "title_tokens": title_tokens,
        "lyrics_tokens": lyrics_tokens,
        "title_processed": " ".join(title_tokens),
        "lyrics_processed": " ".join(lyrics_tokens),
        "token_count": len(lyrics_tokens),
    }