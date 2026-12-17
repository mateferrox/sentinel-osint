from app.models.search import SocialProfile
from app.utils.normalization import (clean_text, normalize_url, normalize_username)

class NormalizationService:
    
    def normalize_profile(self, profile: SocialProfile) -> SocialProfile:
        return profile.model_copy(
            update = {
                "username": normalize_username(profile.username),
                "display_name": clean_text(profile.display_name),
                "url": normalize_url(profile.url),
                "normalized": True
            }
        )
    

    def normalize_profiles(self, profiles: list[SocialProfile]) -> list[SocialProfile]:
        return [
            self.normalize_profile(profile)
            for profile in profiles
        ]