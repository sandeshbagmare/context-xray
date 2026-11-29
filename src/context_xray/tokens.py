"""Deterministic text estimates; no tokenizer downloads or provider calls."""

COUNT_METHOD = "utf8_bytes_div4_ceiling"


def count_text(text: str) -> int:
    """Estimate text tokens from UTF-8 bytes; this is never provider usage."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    try:
        size = len(text.encode("utf-8"))
    except UnicodeEncodeError as error:
        raise ValueError("text must contain valid Unicode") from error
    return (size + 3) // 4
