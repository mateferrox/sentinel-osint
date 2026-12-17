from enum import Enum
from pydantic import BaseModel, Field

class Platform(str, Enum):
    FACEBOOK = "facebook"
    INSTAGRAM = "instagram"
    TIKTOK = "tiktok"
    LINKEDIN = "linkedin"
    GITHUB = "github"
    YOUTUBE = "youtube"

class SearchRequest(BaseModel):
    first_name: str = Field(min_length=2, max_length=80)
    last_name: str = Field(min_length=2, max_length=80)
    location: str | None = Field(default=None, max_length=100)
    username: str | None = Field(default=None, max_length=100)
    country: str | None = Field(default=None, min_length=2, max_length=100)

    platforms: list[Platform] = Field(
        default_factory=lambda: [
            Platform.FACEBOOK,
            Platform.INSTAGRAM,
            Platform.TIKTOK,
            Platform.YOUTUBE
        ],
        min_length=1
    )

    authorized: bool = False

class SocialProfile(BaseModel):
    platform: Platform
    username: str
    display_name: str
    url: str
    country: str | None = None
    source: str
    verified: bool = False
    normalized: bool = False
    evidence_id: str | None = None

class ProviderReport(BaseModel):
    platform: Platform
    status: str
    total_results: int = 0
    duration_ms: float = 0
    error: str | None = None

class SearchResponse(BaseModel):
    search_id: str
    status: str
    total_results: int
    simulated: bool
    profiles: list[SocialProfile]
    duration_ms: float = 0
    providers: list[ProviderReport] = Field(default_factory = list)