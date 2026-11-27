"""Build one Publer bulk-scheduling CSV per network from an approved batch.

Usage:
    python publer_csv.py posts.json output_dir

posts.json is a list of objects:
    {"network": "x-instagram" | "x" | "instagram",   # x-instagram = same post on both
     "date": "2026/12/08 09:00",          # AAAA/MM/DD HH:MM, 24 h
     "text": "Post text...",
     "media_urls": ["https://..."],        # optional, public URLs in order
     "alt_texts": ["..."],                 # optional, one per image
     "label": "TS semana 2026-12-07",      # optional
     "comment": ""}                        # optional

Writes <output_dir>/<network>.csv with Publer's column order and prints a summary.
Posts containing unresolved placeholders like [código] are rejected.
"""
import csv
import json
import re
import sys
from datetime import datetime
from pathlib import Path

HEADERS = [
    "Date", "Text", "Link", "Media URL", "Title", "Label", "Alt text(s)", "Comment(s)",
    "Pin board, FB album, or Google category", "Post subtype", "CTA", "Reminder",
]
NETWORKS = {"x-instagram", "x", "instagram"}
PLACEHOLDER = re.compile(r"\[[^\]]+\]")
X_LIMIT = 280


def x_length(text: str) -> int:
    """Approximate X's weighted count: URLs count 23, other characters 1 (wide chars 2)."""
    text = re.sub(r"https?://\S+", "x" * 23, text)
    return sum(2 if ord(c) > 0x2000 and not 0x2010 <= ord(c) <= 0x2027 else 1 for c in text)


def main(src: str, out_dir: str) -> int:
    posts = json.loads(Path(src).read_text(encoding="utf-8"))
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    rows = {n: [] for n in NETWORKS}
    errors = []
    for i, p in enumerate(posts, 1):
        net = p.get("network", "").lower()
        if net not in NETWORKS:
            errors.append(f"post {i}: unknown network {net!r}")
            continue
        try:
            datetime.strptime(p["date"], "%Y/%m/%d %H:%M")
        except (KeyError, ValueError):
            errors.append(f"post {i} ({net}): date must be AAAA/MM/DD HH:MM")
            continue
        text = p.get("text", "").strip()
        if not text:
            errors.append(f"post {i} ({net}): empty text")
            continue
        if PLACEHOLDER.search(text):
            errors.append(f"post {i} ({net}): unresolved placeholder {PLACEHOLDER.search(text).group()}")
            continue
        if net in ("x", "x-instagram") and x_length(text) > X_LIMIT:
            errors.append(f"post {i} ({net}): {x_length(text)} characters, over {X_LIMIT}")
            continue
        media = p.get("media_urls") or []
        if any(not m.startswith(("http://", "https://")) for m in media):
            errors.append(f"post {i} ({net}): media must be public URLs")
            continue
        rows[net].append([
            p["date"], text, "", ",".join(media), "", p.get("label", ""),
            "||".join(p.get("alt_texts") or []), p.get("comment", ""), "", "", "", "",
        ])
    for net, data in rows.items():
        if not data:
            continue
        path = out / f"{net}.csv"
        with path.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, quoting=csv.QUOTE_ALL)
            w.writerow(HEADERS)
            w.writerows(sorted(data))
        no_media = sum(1 for r in data if not r[3])
        print(f"{path}: {len(data)} posts ({no_media} without media URL)")
    for e in errors:
        print("REJECTED", e)
    return 1 if errors else 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1], sys.argv[2]))
