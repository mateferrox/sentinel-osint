from app.models.search import SocialProfile
from app.utils.normalization import normalize_url


class DeduplicationService:

    def generate_key(self, profile: SocialProfile) -> tuple[str, str, str]:
        return (profile.platform.value, profile.source, normalize_url(profile.url))
    
    def deduplicate(self, profiles: list[SocialProfile]) -> list[SocialProfile]:
        unique_profiles = {}

        for profile in profiles:
            key = self.generate_key(profile)

            if key not in unique_profiles:
                unique_profiles[key] = profile
        
        return list(unique_profiles.values())