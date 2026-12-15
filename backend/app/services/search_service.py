from uuid import uuid4

from app.models.search import (
    Plaform,
    SearchRequest,
    SearchResponse,
    SocialProfile
)

LAB_PROFILES = [
    {
        "first_name": "Mario",
        "last_name": "Rossi",
        "location": "Padova",
        "platform": Plaform.INSTAGRAM,
        "username": "mario_rossi_lab",
        "url": "https://example.com/instagram/demo"
    },
    {
        "first_name": "Mario",
        "last_name": "Rossi",
        "location": "Padova",
        "platform": Plaform.FACEBOOK,
        "username": "mario.rossi.lab",
        "url": "https://example.com/facebook/demo"
    },
    {
        "first_name": "Mario",
        "last_name": "Rossi",
        "location": "Padova",
        "platform": Plaform.TIKTOK,
        "username": "mariorossi_lab",
        "url": "https://example.com/tiktok/demo"
    }
]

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

            profiles.append(SocialProfile(
                platform = record["platform"],
                username = record["username"],
                display_name = (
                    f'{record["first_name"]} '
                    f'{record["last_name"]}'
                ),
                url = record["url"],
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