"""Daily kanji-word quiz generator for japanese-prep.

Parses every 02-kanji/n3-batch-*.md table, collects (word, reading, meaning) entries,
and writes quizzes/<date>.md + quizzes/TODAY.md. Deterministic per date (seeded),
so re-running the same day gives the same quiz.

Usage: python tools/quiz/make_quiz.py [YYYY-MM-DD]
"""
import datetime as dt
import glob
import os
import random
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
EXAM = dt.date(2026, 12, 6)
KANJI = re.compile(r"[\u4e00-\u9fff\u3005]")
ENTRY = re.compile(r"([^\s,()/]+)\s+([\u3041-\u309f\u30fc]+)(?:\s*\(([^)]*)\))?")


def load_words():
    words, seen = [], set()
    for path in sorted(glob.glob(os.path.join(ROOT, "02-kanji", "n3-batch-*.md"))):
        batch = re.search(r"batch-(\d+)", path).group(1)
        for line in open(path, encoding="utf-8"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) < 4 or not cells[0].isdigit():
                continue
            for m in ENTRY.finditer(cells[3]):
                w, r, own = m.group(1), m.group(2), m.group(3)
                if not KANJI.search(w) or w in seen:
                    continue
                seen.add(w)
                # own=None: the table gave no gloss for this word; show the head kanji's
                # meaning as a hint instead of pretending it is the word's meaning.
                meaning = own if own else f"(has {cells[1]} = {cells[2]})"
                words.append((w, r, meaning, batch, bool(own)))
    return words


def build(day):
    words = load_words()
    if len(words) < 20:
        sys.exit(f"only {len(words)} words parsed - table format changed?")
    rng = random.Random(day.isoformat())
    # Part B needs a real gloss, so draw it only from words that have their own meaning.
    recall = rng.sample([w for w in words if w[4]], 8)
    read = rng.sample([w for w in words if w not in recall], 12)
    pick = read + recall
    left = (EXAM - day).days
    if left > 0:
        head = f"**{left} day{'s' if left != 1 else ''} to JLPT N3 (2026-12-06).**"
    elif left == 0:
        head = "**Exam day. Check-in 12:05-12:30. Breathe; never leave a blank.**"
    else:
        head = "N3 is done - this quiz keeps the kanji alive for N2."
    out = [f"# Daily kanji quiz - {day.isoformat()}", "", head, "",
           f"Pool: {len(words)} words from {len(set(w[3] for w in words))} batches. "
           "Say each answer **aloud** before opening the answers.", "",
           "## A. Read it (write the hiragana)", ""]
    for i, (w, r, m, b, _) in enumerate(read, 1):
        out.append(f"{i}. {w}")
    out += ["", "## B. Which word? (meaning + reading -> picture the kanji)", ""]
    for i, (w, r, m, b, _) in enumerate(recall, 13):
        out.append(f"{i}. {m} - {r}")
    out += ["", "<details><summary>Answers</summary>", "", "| # | Word | Reading | Meaning | Batch |",
            "|---|---|---|---|---|"]
    for i, (w, r, m, b, _) in enumerate(pick, 1):
        out.append(f"| {i} | {w} | {r} | {m} | {b} |")
    out += ["", "</details>", "",
            "Score yourself out of 20 and tell the coach (it goes in PROGRESS.md).", ""]
    text = "\n".join(out)
    qdir = os.path.join(ROOT, "quizzes")
    os.makedirs(qdir, exist_ok=True)
    open(os.path.join(qdir, f"{day.isoformat()}.md"), "w", encoding="utf-8").write(text)
    open(os.path.join(qdir, "TODAY.md"), "w", encoding="utf-8").write(text)
    print(f"quiz {day} written, pool={len(words)}")


if __name__ == "__main__":
    d = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else \
        (dt.datetime.utcnow() + dt.timedelta(hours=5, minutes=30)).date()
    build(d)
