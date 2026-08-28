#!/usr/bin/env python3
"""gen-book-audio.py — render a plain-text book chapter to a 24kHz WAV via Kokoro-82M.

Split chapters/paragraphs into sentence-sized chunks and feed each to Kokoro
to avoid the per-call length limit. Concatenates with short gaps.

Usage: python3 scripts/gen-book-audio.py --input text.txt --output track.wav --voice af_heart
"""
import argparse, re, sys
from pathlib import Path


def split_chunks(text, max_chars=400):
    # Break into paragraphs first, then split long ones by sentence.
    para_re = re.compile(r'\n\s*\n')
    paragraphs = [p.strip() for p in para_re.split(text) if p.strip()]
    chunks = []
    for p in paragraphs:
        if len(p) <= max_chars:
            chunks.append(p)
        else:
            # split into sentences
            sents = re.split(r'(?<=[.!?])\s+', p)
            cur = ""
            for s in sents:
                if not s.strip():
                    continue
                if len(cur) + len(s) + 1 <= max_chars:
                    cur = (cur + " " + s).strip() if cur else s
                else:
                    if cur:
                        chunks.append(cur)
                    cur = s
            if cur:
                chunks.append(cur)
    return chunks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", required=True, help=".wav path")
    ap.add_argument("--voice", default="af_heart")
    args = ap.parse_args()

    text = Path(args.input).read_text(encoding="utf-8", errors="replace").strip()
    chunks = split_chunks(text)
    if not chunks:
        sys.exit("ERROR: no text to render")

    from kokoro import KPipeline
    import numpy as np
    from scipy.io.wavfile import write as wav_write

    SR = 24000
    pipe = KPipeline(lang_code="a", device="cpu")

    out = []
    for i, ch in enumerate(chunks):
        rendered = False
        for ws in pipe(ch, voice=args.voice, speed=1.0):
            if ws.audio is None:
                continue
            arr = ws.audio.numpy() if hasattr(ws.audio, "numpy") else np.asarray(ws.audio)
            out.append(arr.astype("float32"))
            out.append(np.zeros(int(SR * 1.2), dtype="float32"))  # 1.2s gap
            rendered = True
        if not rendered:
            sys.stderr.write(f"# warn: chunk {i} produced no audio\n")

    if not out:
        sys.exit("ERROR: kokoro generated no audio")

    audio = np.concatenate(out)
    peak = max(1e-6, float(np.max(np.abs(audio))))
    audio = (audio / peak).astype("float32")
    pcm = np.int16(np.clip(audio, -1, 1) * 32767)
    wav_write(args.output, SR, pcm)
    print(f"rendered: {len(audio)/SR:.1f}s, chunks={len(chunks)}, voice={args.voice}")


if __name__ == "__main__":
    main()
