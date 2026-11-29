"""Repo sanity checks for japanese-prep (run by CI on every push).

1. Every kanji batch table parses and each row has at least one word + hiragana reading.
2. No duplicate head kanji across batches.
3. Every kanji row is followed by a visual sub-row whose KanjiVG image is THAT kanji
   (catches a mistyped codepoint showing the wrong character).
4. Multiple-choice drills: answer positions are not skewed to one option (a pattern you
   would learn unconsciously), and every answer is 1-4.
"""
import glob
import os
import re
import sys
from collections import Counter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ENTRY = re.compile(r"([^\s,()/]+)\s+([\u3041-\u309f\u30fc]+)")
IMG = re.compile(r"kanjivg/master/kanji/([0-9a-f]{5})\.svg")
errors = []

heads = {}
for path in sorted(glob.glob(os.path.join(ROOT, "02-kanji", "n3-batch-*.md"))):
    name = os.path.basename(path)
    rows = visuals = 0
    last = None  # (kanji, line no) of the previous main row still waiting for its visual
    for n, line in enumerate(open(path, encoding="utf-8"), 1):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 4:
            continue
        if cells[0].isdigit():
            if last:
                errors.append(f"{name}:{last[1]} kanji {last[0]} has no visual sub-row")
            rows += 1
            k = cells[1]
            if k in heads:
                errors.append(f"{name}:{n} kanji {k} already in {heads[k]}")
            heads[k] = name
            if not ENTRY.search(cells[3]):
                errors.append(f"{name}:{n} no 'word reading' pair in: {cells[3]}")
            last = (k, n)
        elif cells[0] == "" and last:
            m = IMG.search(cells[1])
            if not m:
                errors.append(f"{name}:{n} visual row for {last[0]} has no KanjiVG image")
            elif int(m.group(1), 16) != ord(last[0]):
                errors.append(f"{name}:{n} image {m.group(1)} is not {last[0]} ({ord(last[0]):05x})")
            if not cells[3]:
                errors.append(f"{name}:{n} visual row for {last[0]} has no description")
            visuals += 1
            last = None
    if last:
        errors.append(f"{name}:{last[1]} kanji {last[0]} has no visual sub-row")
    if rows == 0:
        errors.append(f"{name}: no table rows parsed")
    print(f"{name}: {rows} kanji, {visuals} visuals")

for path in sorted(glob.glob(os.path.join(ROOT, "03-grammar", "grammar-drill-*.md"))):
    name = os.path.basename(path)
    ans, in_ans = [], False
    for line in open(path, encoding="utf-8"):
        if line.startswith("## Answers"):
            in_ans = True
            continue
        m = re.match(r"\|\s*\d+\s*\|\s*(\d)", line)
        if in_ans and m:
            ans.append(int(m.group(1)))
    if not ans:
        errors.append(f"{name}: no answers table found")
        continue
    if any(a not in (1, 2, 3, 4) for a in ans):
        errors.append(f"{name}: answer outside 1-4")
    c = Counter(ans)
    if len(ans) >= 8 and c.most_common(1)[0][1] > 0.6 * len(ans):
        errors.append(f"{name}: answers skewed {dict(c)} - reshuffle options")
    print(f"{name}: {len(ans)} answers, distribution {dict(sorted(c.items()))}")

print(f"total head kanji: {len(heads)}")
if errors:
    print("\nFAILED:")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print("all checks passed")
