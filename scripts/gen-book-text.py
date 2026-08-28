#!/usr/bin/env python3
"""gen-book-text.py — extract plain verse text from an SGSS book HTML file.

Reads books/NN-Name.html, pulls the verse paragraphs (<p class="verse">),
strips HTML, decodes entities, and writes clean plain text (chapter headers
kept as 'Chapter N' lines) to --output.

Usage: python3 scripts/gen-book-text.py --input books/01-Genesis.html --output out.txt
"""
import argparse, html, re, sys
from pathlib import Path


def extract(text):
    # Grab only <p class="verse">...</p> blocks plus <h2>Chapter ...</h2> headers.
    # (Verse numbers are in <span class="vnum">N</span> — we drop them; TTS adds natural pauses.)
    verses = re.findall(r'<p[^>]*class="verse"[^>]*>(.*?)</p>', text, flags=re.S)
    chapters = re.findall(r'<h2>(.*?)</h2>', text, flags=re.S)

    out_lines = []
    # Prepend chapter headers in order. Each chapter header precedes its verses
    # in document order, so we pair them by walking the body.
    body = text

    # Split body on the first chapter header start so we can walk sequentially.
    # Pattern: chapter header then its verses until next chapter header.
    segments = re.split(r'(<h2>.*?</h2>)', body, flags=re.S)
    # segments alternates: preamble, header, content, header, content...
    current_ch = None
    buf = []
    for seg in segments:
        if re.match(r'<h2>', seg):
            # flush previous
            if current_ch is not None and buf:
                out_lines.append(current_ch)
                out_lines.extend(buf)
                buf = []
            current_ch = re.sub(r'<[^>]+>', '', seg).strip()
        else:
            # pull verses out of this content segment
            vs = re.findall(r'<p[^>]*class="verse"[^>]*>(.*?)</p>', seg, flags=re.S)
            for v in vs:
                clean = re.sub(r'<[^>]+>', '', v)
                clean = html.unescape(clean).strip()
                # drop the leading vnum token if it leaked
                clean = re.sub(r'^\d+\s*', '', clean)
                if clean:
                    buf.append(clean)
    # flush last
    if current_ch is not None and buf:
        out_lines.append(current_ch)
        out_lines.extend(buf)

    # fallback: if regex walk produced nothing, just dump all verses with chapter numbers
    if not out_lines:
        for i, v in enumerate(verses):
            clean = re.sub(r'<[^>]+>', '', v)
            clean = html.unescape(clean).strip()
            clean = re.sub(r'^\d+\s*', '', clean)
            if clean:
                out_lines.append(clean)

    if not out_lines:
        sys.exit("ERROR: no verses extracted")

    # Join with blank lines (paragraph breaks); Kokoro handles long text.
    return "\n\n".join(out_lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", required=True)
    args = ap.parse_args()
    md = Path(args.input).read_text(encoding="utf-8", errors="replace")
    text = extract(md)
    Path(args.output).write_text(text, encoding="utf-8")
    print(f"extracted {len(text.split())} words to {args.output}")


if __name__ == "__main__":
    main()
