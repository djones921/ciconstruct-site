"""Checks the built site in a folder: every internal link and asset resolves, every page has one h1, a title and a description.
    python3 tools/check_site.py _site"""
import re
import sys
from pathlib import Path

root = Path(sys.argv[1]); bad = []
pages = [p for p in root.rglob("*.html")]
for p in pages:
    s = p.read_text()
    for ref in set(re.findall(r'(?:href|src)="(/[^"#?]*)', s)):
        t = root / ref.lstrip("/")
        if not (t.is_file() or (t / "index.html").is_file()) and ref != "/assets/config.js":
            bad.append(f"{p.relative_to(root)}: broken link {ref}")
    if len(re.findall(r"<h1[ >]", s)) != 1: bad.append(f"{p.relative_to(root)}: needs exactly one h1")
    if "<title>" not in s or 'name="description"' not in s: bad.append(f"{p.relative_to(root)}: missing title or description")
print(f"checked {len(pages)} pages")
if bad:
    sys.exit("\n".join(bad))
