from tokenlens.tokens import count_tokens, counting_method


def test_count_tokens_known_string():
    # "hello world" is 2 tokens under cl100k_base.
    result = count_tokens("hello world")
    if result.method.startswith("tiktoken"):
        assert result.tokens == 2
        assert result.is_exact_tokenizer
    else:  # documented fallback must still be labelled an estimate
        assert result.method == "chars/4-estimate"
        assert result.tokens > 0


def test_count_tokens_empty():
    assert count_tokens("").tokens == 0


def test_method_is_reported():
    assert counting_method() in ("tiktoken-cl100k_base", "chars/4-estimate")
