"""SKILL.md follows the ASD-STE100 Simplified Technical English writing rules (task ste100-skill).

The model reads SKILL.md every session. Short, active sentences with one meaning each keep the
instruction out of the clause list. Prose only: front matter, code blocks, tables and headings are
skipped, and a backtick span is one technical name (one word).
"""
import re
from pathlib import Path

PKG = Path(__file__).resolve().parents[1]
SKILL = PKG / "skill" / "add" / "SKILL.md"

MAX_WORDS = 25          # ASD-STE100 rule 5.1 (descriptive); one cap for all prose
MAX_SENTENCES = 6       # ASD-STE100 rule 6.6
WORD_CEILING = 2209     # SKILL.md at 4.1.0: the rewrite must not grow it
UNAPPROVED = ("via", "e.g.", "i.e.", "etc", "utilize", "leverage", "whilst", "in order to",
              "ensure", "should", "could", "would", "might")


def _paragraphs(text: str) -> list[str]:
    text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"</?constraints>", "", text)
    paras, cur = [], []
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("#") or s.startswith("|"):
            if cur:
                paras.append(" ".join(cur))
                cur = []
            continue
        if re.match(r"^(\d+\.|-|\*)\s", s) and cur:
            paras.append(" ".join(cur))
            cur = []
        cur.append(s)
    if cur:
        paras.append(" ".join(cur))
    return paras


def _sentences(para: str) -> list[str]:
    para = re.sub(r"`[^`]*`", "CODE", para)
    para = re.sub(r"^(\d+\.|-|\*)\s+", "", para)
    # Only . ? ! end a sentence: a semicolon or a dash joins two sentences into one long one.
    return [s for s in re.split(r"(?<=[.?!])\s+(?=[A-Z*(])", para) if s.strip()]


def _words(sentence: str) -> list[str]:
    return re.findall(r"[A-Za-z0-9][\w'’/→<>-]*", sentence)


def _text() -> str:
    return SKILL.read_text(encoding="utf-8")


def test_every_sentence_is_at_most_25_words():
    long = [(len(_words(s)), s[:90]) for p in _paragraphs(_text()) for s in _sentences(p)
            if len(_words(s)) > MAX_WORDS]
    assert not long, f"{len(long)} sentences over {MAX_WORDS} words: {sorted(long, reverse=True)[:5]}"


def test_every_paragraph_is_at_most_6_sentences():
    big = [(len(_sentences(p)), p[:70]) for p in _paragraphs(_text()) if len(_sentences(p)) > MAX_SENTENCES]
    assert not big, f"paragraphs over {MAX_SENTENCES} sentences: {big}"


def test_no_unapproved_words():
    prose = " ".join(_paragraphs(_text()))
    found = [w for w in UNAPPROVED if re.search(rf"(?<![\w.]){re.escape(w)}(?![\w])", prose, re.I)]
    assert not found, f"non-STE words in SKILL.md: {found}"


def test_no_word_growth():
    assert len(_text().split()) <= WORD_CEILING, f"SKILL.md grew to {len(_text().split())} words"
