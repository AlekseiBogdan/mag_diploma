from src.attacks import (
    make_rng,
    paragraph_shuffle,
    punctuation_noise,
    spelling_noise,
    unicode_whitespace_noise,
)


def _remove_invisible_chars(text: str) -> str:
    return text.replace("\u200b", "").replace("\u200c", "").replace("\u200d", "")


def test_unicode_whitespace_noise_changes_text_and_keeps_content_visible() -> None:
    text = "This is a short academic sentence."
    attacked = unicode_whitespace_noise(
        text,
        make_rng(1),
        zero_width_rate=0.5,
        space_noise_rate=0.5,
    )

    assert attacked != text
    assert "This" in _remove_invisible_chars(attacked)


def test_spelling_noise_is_deterministic() -> None:
    text = "This academic sentence contains several mutable words."

    first = spelling_noise(text, make_rng(7), word_noise_rate=0.5)
    second = spelling_noise(text, make_rng(7), word_noise_rate=0.5)

    assert first == second
    assert first != text


def test_punctuation_noise_is_deterministic() -> None:
    text = "First sentence, with punctuation. Second sentence: more detail!"

    first = punctuation_noise(text, make_rng(11), punctuation_noise_rate=0.8)
    second = punctuation_noise(text, make_rng(11), punctuation_noise_rate=0.8)

    assert first == second
    assert first != text


def test_paragraph_shuffle_uses_paragraphs_when_available() -> None:
    text = "Paragraph one.\n\nParagraph two.\n\nParagraph three."

    attacked = paragraph_shuffle(text, make_rng(3))

    assert attacked != text
    assert sorted(attacked.split("\n\n")) == sorted(text.split("\n\n"))


def test_paragraph_shuffle_falls_back_to_sentence_blocks() -> None:
    text = "One sentence. Two sentence. Three sentence. Four sentence. Five sentence. Six sentence."

    attacked = paragraph_shuffle(text, make_rng(5), sentences_per_block=2)

    assert attacked != text
    assert "One sentence." in attacked
    assert "Six sentence." in attacked
