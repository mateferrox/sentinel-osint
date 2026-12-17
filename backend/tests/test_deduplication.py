from app.models.search import (Platform, SocialProfile)
from app.services.deduplication_service import (DeduplicationService)

def create_profile(plaform: Platform = Platform.INSTAGRAM) -> SocialProfile:
    return SocialProfile(
        platform = plaform,
        username = "sentinel_lab",
        display_name = "Sentinel Lab",
        url = "https://example.com/demo",
        source = "synthetic_lab_dataset"
    )

def test_remove_duplicates():
    service = DeduplicationService()
    profiles = [create_profile(), create_profile()]
    results = service.deduplicate(profiles)
    assert len(results) == 1

def test_preserve_distinct_platforms():
    service = DeduplicationService()
    profiles = [create_profile(Platform.INSTAGRAM), create_profile(Platform.TIKTOK)]
    results = service.deduplicate(profiles)
    assert len(results) == 2