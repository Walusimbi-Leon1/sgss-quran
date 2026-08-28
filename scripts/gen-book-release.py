#!/usr/bin/env python3
"""gen-book-release.py — emit release notes Markdown for a per-book audiobook release."""
import argparse, textwrap

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--title", required=True)
    ap.add_argument("--book-num", default="?")
    ap.add_argument("--words", default="?")
    ap.add_argument("--chapters", default="?")
    ap.add_argument("--duration", default="?")
    ap.add_argument("--voice", default="af_heart")
    ap.add_argument("--speed", default="0.85")
    ap.add_argument("--bitrate", default="128k")
    a = ap.parse_args()
    print(f"""## Audiobook — {a.title} (Book {a.book_num})

TTS-generated audiobook for the SGSS scriptures, rendered book-by-book so each
book is published as its own release.

**Engine:** Kokoro-82M (open-weight TTS, 82M parameters)
**Voice:** {a.voice} (warm, expressive American female)
**Speed:** 15% slower (atempo={a.speed} via ffmpeg)
**Quality:** {a.bitrate} MP3
**Duration:** ~{a.duration} minutes
**Content:** Complete book — {a.words} words, {a.chapters} chapters

> This is one release in a sequential series. The pipeline processes one book per
> day (cron), advancing through the canon in order. Each release captures the
> source text at generation time.

Generated via GitHub Actions — Kokoro-82M self-contained pipeline (no VPS).
""")


if __name__ == "__main__":
    main()
