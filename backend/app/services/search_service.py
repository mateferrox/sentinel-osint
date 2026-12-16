import json
from pathlib import Path
from uuid import uuid4

from app.models.search import (
    Platform,
    SearchRequest,
    SearchResponse,
    SocialProfile
)

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "lab_profiles.json"

def load_lab_profiles() -> list[dict]:
    with DATA_FILE.open(encoding = "utf-8") as file:
        profiles = json.load(file)
    
    for profile in profiles:
        profile["platform"] = Platform(profile["platform"])
    
    return profiles

LAB_PROFILES = load_lab_profiles()

class SearchService:

    async def search(self, request: SearchRequest):

        if not request.authorized:
            raise PermissionError("Analysis authorization required")
        
        profiles = []

        for record in LAB_PROFILES:
            if record["platform"] not in request.platforms:
                continue
            
            if (record["first_name"].casefold() != request.first_name.strip().casefold()):
                continue
            
            if (record["last_name"].casefold() != request.last_name.strip().casefold()):
                continue
            
            if request.location and (record["location"].casefold() != request.location.strip().casefold()):
                continue
            
            if request.username and (record["username"].casefold() != request.username.strip().casefold()):
                continue

            if request.country and (record["country"].casefold() != request.country.strip().casefold()):
                continue

            profiles.append(SocialProfile(
                platform = record["platform"],
                username = record["username"],
                display_name = (
                    f'{record["first_name"]} '
                    f'{record["last_name"]}'
                ),
                url = record["url"],
                country = record["country"],
                source = "synthetic_lab_dataset",
                verified = False
            ))
        
        return SearchResponse(
            search_id = str(uuid4()),
            status = "completed",
            total_results = len(profiles),
            simulated = True,
            profiles = profiles
        )