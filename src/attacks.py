import random
import re
import string


ZERO_WIDTH_CHARS = ("\u200b", "\u200c", "\u200d")
SPACE_REPLACEMENTS = ("\u00a0", "  ", "\t", "\n")
PUNCTUATION_CHARS = ".,;:!?"


def make_rng(seed: int | None) -> random.Random:
    return random.Random(seed)


def unicode_whitespace_noise(
    text: str,
    rng: random.Random,
    zero_width_rate: float = 0.015,
    space_noise_rate: float = 0.10,
) -> str:
    """Inject invisible Unicode characters and irregular whitespace."""
    if not text:
        return text

    output: list[str] = []
    for char in text:
        if char == " " and rng.random() < space_noise_rate:
            output.append(rng.choice(SPACE_REPLACEMENTS))
        else:
            output.append(char)

        if not char.isspace() and rng.random() < zero_width_rate:
            output.append(rng.choice(ZERO_WIDTH_CHARS))

    return "".join(output)


def _mutate_word(word: str, rng: random.Random) -> str:
    if len(word) <= 2:
        return word

    operation = rng.choice(("delete", "swap", "duplicate", "substitute"))
    idx = rng.randrange(1, len(word) - 1)

    if operation == "delete":
        return word[:idx] + word[idx + 1 :]

    if operation == "swap" and idx < len(word) - 1:
        chars = list(word)
        chars[idx], chars[idx + 1] = chars[idx + 1], chars[idx]
        return "".join(chars)

    if operation == "duplicate":
        return word[:idx] + word[idx] + word[idx:]

    if word[idx].isalpha():
        alphabet = string.ascii_lowercase if word[idx].islower() else string.ascii_uppercase
        replacement = rng.choice(alphabet.replace(word[idx], "") or alphabet)
        return word[:idx] + replacement + word[idx + 1 :]

    return word


def spelling_noise(
    text: str,
    rng: random.Random,
    word_noise_rate: float = 0.03,
) -> str:
    """Apply simple typo-like character edits to a fraction of words."""
    if not text:
        return text

    tokens = text.split(" ")
    changed = False
    output: list[str] = []
    for token in tokens:
        if any(char.isalpha() for char in token) and rng.random() < word_noise_rate:
            mutated = _mutate_word(token, rng)
            changed = changed or mutated != token
            output.append(mutated)
        else:
            output.append(token)

    if not changed:
        candidates = [idx for idx, token in enumerate(output) if len(token) > 2 and any(c.isalpha() for c in token)]
        if candidates:
            idx = rng.choice(candidates)
            output[idx] = _mutate_word(output[idx], rng)

    return " ".join(output)


def punctuation_noise(
    text: str,
    rng: random.Random,
    punctuation_noise_rate: float = 0.15,
) -> str:
    """Delete, duplicate, or replace a fraction of punctuation marks."""
    if not text:
        return text

    output: list[str] = []
    changed = False
    for char in text:
        if char in PUNCTUATION_CHARS and rng.random() < punctuation_noise_rate:
            operation = rng.choice(("delete", "duplicate", "replace"))
            changed = True
            if operation == "delete":
                continue
            if operation == "duplicate":
                output.append(char * 2)
            else:
                output.append(rng.choice(PUNCTUATION_CHARS.replace(char, "") or PUNCTUATION_CHARS))
        else:
            output.append(char)

    if not changed:
        insertion_points = [idx for idx, char in enumerate(output) if char == " "]
        if insertion_points:
            idx = rng.choice(insertion_points)
            output[idx] = rng.choice((",", ";", ":")) + output[idx]

    return "".join(output)


def _split_sentence_units(text: str, sentences_per_block: int) -> list[str]:
    sentences = re.findall(r"[^.!?]+[.!?]*", text)
    sentences = [sentence.strip() for sentence in sentences if sentence.strip()]
    if len(sentences) <= 1:
        return []
    return [
        " ".join(sentences[idx : idx + sentences_per_block])
        for idx in range(0, len(sentences), sentences_per_block)
    ]


def paragraph_shuffle(
    text: str,
    rng: random.Random,
    sentences_per_block: int = 3,
) -> str:
    """Shuffle paragraphs; if there are no paragraph breaks, shuffle sentence blocks."""
    if not text:
        return text

    paragraphs = [part.strip() for part in re.split(r"\n\s*\n", text) if part.strip()]
    separator = "\n\n"
    units = paragraphs
    if len(units) <= 1:
        units = _split_sentence_units(text, max(1, sentences_per_block))
        separator = " "

    if len(units) <= 1:
        return text

    indices = list(range(len(units)))
    rng.shuffle(indices)
    if indices == list(range(len(units))):
        indices = indices[1:] + indices[:1]
    return separator.join(units[idx] for idx in indices)


ATTACKS = {
    "unicode_whitespace_noise": unicode_whitespace_noise,
    "spelling_noise": spelling_noise,
    "punctuation_noise": punctuation_noise,
    "paragraph_shuffle": paragraph_shuffle,
}
