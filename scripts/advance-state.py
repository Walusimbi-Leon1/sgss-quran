#!/usr/bin/env python3
"""advance-state.py — bump the currentBook pointer in audiobook/.state.json
so the next daily run processes the following book."""
import argparse, json

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", required=True)
    ap.add_argument("--title", default="")
    a = ap.parse_args()
    try:
        with open(a.state) as f:
            s = json.load(f)
    except Exception:
        s = {"currentBook": 0}
    s["currentBook"] = s.get("currentBook", 0) + 1
    if a.title:
        done = s.get("booksDone", [])
        done.append(a.title)
        if len(done) > 10:
            done = done[-10:]
        s["booksDone"] = done
    with open(a.state, "w") as f:
        json.dump(s, f, indent=2)
    print(f"advanced currentBook to {s['currentBook']}")


if __name__ == "__main__":
    main()
