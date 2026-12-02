"""Crawler korpus lirik lagu Indonesia dari lirik.kapanlagi.com."""
from __future__ import annotations

import argparse
import csv
import hashlib
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

from src.config import BOILERPLATE_PATTERNS, CRAWL_LOG, CRAWL_USER_AGENT, RAW_CSV, RAW_DIR, SEED_ARTISTS

BASE = "https://lirik.kapanlagi.com"
ARTIST_PAGE_LIMIT = 10
BOILERPLATE_RE = [re.compile(p, re.IGNORECASE) for p in BOILERPLATE_PATTERNS]
SONG_CSV_FIELDS = ["doc_id", "title", "artist", "lyrics_raw", "url", "source", "crawled_at", "http_status", "content_hash"]
LOG_FIELDS = ["timestamp", "url", "status", "bytes", "error"]


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def normalize_for_hash(text: str) -> str:
    text = re.sub(r"[^a-z0-9\s]", " ", text.lower())
    return re.sub(r"\s+", " ", text).strip()


def content_hash(text: str) -> str:
    return hashlib.sha256(normalize_for_hash(text).encode("utf-8")).hexdigest()


def canonical_url(url: str) -> str:
    parsed = urlparse(urljoin(BASE, url))
    path = parsed.path if parsed.path.endswith("/") else parsed.path + "/"
    return f"{parsed.scheme}://{parsed.netloc}{path}"


def is_song_url(url: str, artist_slug: str) -> bool:
    parts = [p for p in urlparse(url).path.split("/") if p]
    if len(parts) != 3 or parts[0] != "artis" or parts[1] != artist_slug:
        return False
    song = parts[2].lower()
    return not (song.startswith("index") or song in {"", artist_slug} or "terjemahan" in song)


class Crawler:
    def __init__(self, delay: float = 0.5, timeout: int = 25) -> None:
        self.delay = delay
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": CRAWL_USER_AGENT, "Accept-Language": "id-ID,id;q=0.9,en;q=0.7"})
        self.log_rows: list[dict] = []

    def fetch(self, url: str) -> requests.Response | None:
        last_error = ""
        for attempt in range(3):
            try:
                resp = self.session.get(url, timeout=self.timeout)
                self.log_rows.append({"timestamp": utc_now(), "url": url, "status": resp.status_code, "bytes": len(resp.content), "error": ""})
                if resp.status_code == 200:
                    return resp
                if resp.status_code in (403, 429):
                    time.sleep(2 + attempt * 3)
                    continue
                if resp.status_code == 404:
                    return resp
            except requests.RequestException as exc:
                last_error = f"{type(exc).__name__}: {exc}"
                time.sleep(1 + attempt * 2)
        self.log_rows.append({"timestamp": utc_now(), "url": url, "status": 0, "bytes": 0, "error": last_error or "request failed"})
        return None

    def discover_artist_songs(self, artist_slug: str) -> dict[str, str]:
        found: dict[str, str] = {}
        pages = [f"{BASE}/artis/{artist_slug}/"] + [f"{BASE}/artis/{artist_slug}/index{i}.html" for i in range(2, ARTIST_PAGE_LIMIT + 1)]
        for page_url in pages:
            resp = self.fetch(page_url)
            time.sleep(self.delay)
            if resp is None or resp.status_code != 200:
                break
            soup = BeautifulSoup(resp.text, "html.parser")
            new_links = 0
            for anchor in soup.find_all("a", href=True):
                url = canonical_url(anchor["href"])
                if not is_song_url(url, artist_slug) or url in found:
                    continue
                found[url] = anchor.get_text(" ", strip=True)
                new_links += 1
            if new_links == 0:
                break
        return found

    @staticmethod
    def parse_song(html: str, url: str) -> dict[str, str]:
        soup = BeautifulSoup(html, "html.parser")
        page_title = (soup.title.string or "").strip() if soup.title else ""
        title, artist = "", ""
        if " - " in page_title:
            left, right = page_title.split(" - ", 1)
            title = re.sub(r"^lirik\s+(lagu\s+)?", "", left, flags=re.IGNORECASE).split("|", 1)[0].strip()
            artist = right.split("|", 1)[0].strip()
        if not title:
            h1 = soup.find("h1")
            title = h1.get_text(" ", strip=True) if h1 else url.rstrip("/").split("/")[-1]

        container = soup.select_one("div.lyric-body") or soup.select_one("div.lyrics-detail")
        if container is None:
            raise ValueError("container lirik tidak ditemukan")

        spans = container.select("span.lirik-line")
        raw_lines = [span.get_text(" ", strip=True) for span in spans] if spans else container.get_text("\n", strip=True).splitlines()
        lines: list[str] = []
        for line in raw_lines:
            line = re.sub(r"\s+", " ", line).strip()
            if not line or any(p.match(line) for p in BOILERPLATE_RE):
                continue
            if line.lower() in {"advertisement", "share", "trending", "rekomendasi"}:
                continue
            lines.append(line)
        lyrics = "\n".join(lines).strip()
        if len(lyrics) < 80:
            raise ValueError(f"lirik terlalu pendek ({len(lyrics)} karakter)")
        if not artist:
            parts = [p for p in urlparse(url).path.split("/") if p]
            artist = parts[1].replace("-", " ").title() if len(parts) >= 2 else ""
        return {"title": title, "artist": artist, "lyrics_raw": lyrics}

    def save_log(self, path: Path) -> None:
        if not self.log_rows:
            return
        exists = path.exists()
        with path.open("a", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=LOG_FIELDS)
            if not exists:
                writer.writeheader()
            writer.writerows(self.log_rows)
        self.log_rows.clear()


def load_existing(path: Path) -> tuple[set[str], set[str], int]:
    urls, hashes, max_id = set(), set(), 0
    if not path.exists():
        return urls, hashes, max_id
    with path.open("r", newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row.get("url"):
                urls.add(row["url"])
            if row.get("content_hash"):
                hashes.add(row["content_hash"])
            m = re.search(r"(\d+)$", row.get("doc_id", ""))
            if m:
                max_id = max(max_id, int(m.group(1)))
    return urls, hashes, max_id


def round_robin(candidates: dict[str, list[tuple[str, str]]], per_artist: int) -> Iterable[tuple[str, str, str]]:
    queues = {a: items[:per_artist] for a, items in candidates.items() if items}
    while queues:
        for artist in list(queues.keys()):
            items = queues[artist]
            if not items:
                del queues[artist]
                continue
            url, link_title = items.pop(0)
            yield artist, url, link_title


def main() -> None:
    parser = argparse.ArgumentParser(description="Crawl lirik lagu Indonesia dari Kapanlagi")
    parser.add_argument("--max-docs", type=int, default=720)
    parser.add_argument("--delay", type=float, default=0.5)
    parser.add_argument("--per-artist", type=int, default=50)
    parser.add_argument("--fresh", action="store_true")
    parser.add_argument("--artists", default="")
    args = parser.parse_args()

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    (RAW_DIR / "html_samples").mkdir(parents=True, exist_ok=True)
    if args.fresh:
        for path in (RAW_CSV, CRAWL_LOG):
            if path.exists():
                path.unlink()

    existing_urls, existing_hashes, max_id = load_existing(RAW_CSV)
    artists = [a.strip() for a in args.artists.split(",") if a.strip()] or SEED_ARTISTS
    crawler = Crawler(delay=args.delay)

    candidates: dict[str, list[tuple[str, str]]] = {}
    for idx, artist in enumerate(artists, 1):
        print(f"[discover] {idx}/{len(artists)} {artist}")
        songs = crawler.discover_artist_songs(artist)
        candidates[artist] = list(songs.items())
        print(f"[discover] {artist}: {len(songs)} lagu")
        crawler.save_log(CRAWL_LOG)

    csv_exists = RAW_CSV.exists()
    with RAW_CSV.open("a", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=SONG_CSV_FIELDS)
        if not csv_exists:
            writer.writeheader()
        saved, next_id, new_this_run = len(existing_urls), max_id + 1, 0
        seen_hashes = set(existing_hashes)
        try:
            for artist, url, link_title in round_robin(candidates, args.per_artist):
                if saved >= args.max_docs:
                    break
                if url in existing_urls:
                    continue
                resp = crawler.fetch(url)
                time.sleep(args.delay)
                if resp is None or resp.status_code != 200:
                    continue
                try:
                    parsed = crawler.parse_song(resp.text, url)
                except ValueError as exc:
                    print(f"[skip] {url} -> {exc}")
                    continue
                digest = content_hash(parsed["lyrics_raw"])
                if digest in seen_hashes:
                    continue
                doc_id = f"KL-{next_id:04d}"
                writer.writerow({
                    "doc_id": doc_id, "title": parsed["title"] or link_title, "artist": parsed["artist"],
                    "lyrics_raw": parsed["lyrics_raw"], "url": url, "source": "lirik.kapanlagi.com",
                    "crawled_at": utc_now(), "http_status": resp.status_code, "content_hash": digest,
                })
                fh.flush()
                existing_urls.add(url)
                seen_hashes.add(digest)
                next_id += 1
                saved += 1
                new_this_run += 1
                if new_this_run % 10 == 0:
                    print(f"[crawl] saved={saved} (+{new_this_run})")
                    crawler.save_log(CRAWL_LOG)
        finally:
            crawler.save_log(CRAWL_LOG)
    print(f"[done] total docs={saved}; new={new_this_run}")


if __name__ == "__main__":
    main()