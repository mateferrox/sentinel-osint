from rapidfuzz import fuzz
from app.utils.normalization import normalize_text


def text_similarity(first: str, second: str) -> float:
    first = normalize_text(first)
    second = normalize_text(second)

    if not first or not second:
        return 0.0
    
    score = fuzz.ratio(first, second)

    return round(score, 2)


def token_similarity(first: str, second: str) -> float:
    first = normalize_text(first)
    second = normalize_text(second)

    if not first or not second:
        return 0.0
    
    score = fuzz.token_sort_ratio(first, second)

    return round(score, 2)