import pytest
from app.utils.normalization import (clean_text, normalize_text, normalize_username, normalize_url)
from app.utils.similarity import (text_similarity, token_similarity)


def test_clean_text():
    assert clean_text(" Mario  Rossi  ") == "Mario Rossi"

def test_unicode_normalization():
    assert normalize_text("PÀDOVA") == "padova"

def test_username_normalization():
    assert normalize_username(" @sentinel_lab") == "sentinel_lab"

def test_url_normalization():
    assert normalize_url("HTTPS://EXAMPLE.com/demo#bio") == "https://example.com/demo"

def test_invalid_url():
    with pytest.raises(ValueError):
        normalize_url("invalid-url")

def test_identical_text():
    assert text_similarity("Sentinel", "sentinel") == 100.0

def test_token_similarity():
    assert token_similarity("Sentinel OSINT", "OSINT Sentinel") == 100.0