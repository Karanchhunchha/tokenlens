"""Token counting.

Primary counter: tiktoken with the ``cl100k_base`` encoding (the encoding
used by GPT-4-class models; a reasonable, reproducible proxy for the
tokenizers used by current coding agents — it is NOT the exact tokenizer
of any specific agent vendor, and TokenLens says so wherever counts are
shown).

Fallback: if tiktoken is unavailable at runtime, counts fall back to a
chars/4 estimate and are labelled ``estimate`` everywhere they surface.

Every count produced by this module is a ``TokenCount`` carrying the
method used, so callers can label numbers honestly instead of guessing.
"""

from __future__ import annotations

from dataclasses import dataclass

try:  # tiktoken is a declared dependency, but never crash without it.
    import tiktoken

    _ENCODING = tiktoken.get_encoding("cl100k_base")
    _METHOD = "tiktoken-cl100k_base"
except Exception:  # pragma: no cover - exercised only without tiktoken
    _ENCODING = None
    _METHOD = "chars/4-estimate"


@dataclass(frozen=True)
class TokenCount:
    tokens: int
    method: str  # "tiktoken-cl100k_base" or "chars/4-estimate"

    @property
    def is_exact_tokenizer(self) -> bool:
        return self.method.startswith("tiktoken")


def count_tokens(text: str) -> TokenCount:
    """Count tokens in ``text`` with the best available method."""
    if _ENCODING is not None:
        return TokenCount(tokens=len(_ENCODING.encode(text)), method=_METHOD)
    # Documented fallback: ~4 characters per token for English/code text.
    return TokenCount(tokens=max(1, round(len(text) / 4)) if text else 0, method=_METHOD)


def counting_method() -> str:
    """The method currently in effect (for CLI/report labelling)."""
    return _METHOD
