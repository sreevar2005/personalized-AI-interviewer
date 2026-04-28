import re

FILLER_WORDS: tuple[str, ...] = (
    "um", "uh", "er", "ah", "hmm",
    "like", "basically", "actually", "literally",
    "sort of", "kind of", "kinda", "sorta",
    "you know", "i mean", "i guess", "right",
)


def count_filler_words(text: str) -> dict:
    """Return {'total': int, 'by_word': {filler: count}} for the given text."""
    if not text:
        return {"total": 0, "by_word": {}}

    lowered = text.lower()
    by_word: dict[str, int] = {}
    for filler in FILLER_WORDS:
        pattern = r"\b" + re.escape(filler) + r"\b"
        count = len(re.findall(pattern, lowered))
        if count > 0:
            by_word[filler] = count

    return {"total": sum(by_word.values()), "by_word": by_word}


def answer_stats(text: str) -> dict:
    """Return basic stats: word_count, char_count, sentence_count."""
    if not text or not text.strip():
        return {"word_count": 0, "char_count": 0, "sentence_count": 0}

    words = text.split()
    sentences = [s for s in re.split(r"[.!?]+", text) if s.strip()]

    return {
        "word_count": len(words),
        "char_count": len(text),
        "sentence_count": len(sentences),
    }
