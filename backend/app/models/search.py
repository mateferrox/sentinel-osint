from enum import Enum
from pydantic import BaseModel, Field

class Plaform(str, Enum):
    FACEBOOK = "facebook"
    INSTAGRAM = "instagram"
    TIKTOK = "tiktok"
    LINKEDIN = "linkedin"
    GITHUB = "github"

class SearchRequest(BaseModel):
    first_name: str = Field(min_length=2, max_length=80)
    last_name: str = Field(min_length=2, max_length=80)
    location: str | None = Field(default=None, max_length=100)
    username: str | None = Field(default=None, max_length=100)

    platforms: list[Plaform] = Field(
        default_factory=lambda: [
            Plaform.FACEBOOK,
            Plaform.INSTAGRAM,
            Plaform.TIKTOK
        ],
        min_length=1
    )

    authorized: bool = False

class SocialProfile(BaseModel):
    platform: Plaform
    username: str
    display_name: str
    url: str
    source: str
    verified: bool = False

class SearchResponse(BaseModel):
    search_id: str
    status: str
    total_results: int
    simulated: bool
    profiles: list[SocialProfile]