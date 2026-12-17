import re
import unicodedata
from urllib.parse import urlsplit, urlunsplit

def clean_text(value: str) -> str:
    value = unicodedata.normalize("NFC", value)
    value = value.strip()
    value = re.sub(r"\s+", " ", value)
    return value


def normalize_text(value: str) -> str:
    value = clean_text(value)
    value = unicodedata.normalize("NFKD", value)

    value = "".join(
        char
        for char in value
        if not unicodedata.combining(char)
    )

    return value.casefold()


def normalize_username(value: str) -> str:
    value = clean_text(value)
    return value.removeprefix("@")


def normalize_url(value: str) -> str:
    value = value.strip()
    parsed = urlsplit(value)

    if parsed.scheme.lower() not in ("http", "https"):
        raise ValueError("Unsupported URL scheme")
    
    if not parsed.hostname:
        raise ValueError("Invalid URL hostname")
    
    if parsed.username or parsed.password:
        raise ValueError("URL credentials not allowed")
    
    return urlunsplit(
        (
            parsed.scheme.lower(),
            parsed.netloc.lower(),
            parsed.path or "/",
            parsed.query,
            ""
        )
    )