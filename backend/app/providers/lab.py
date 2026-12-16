import asyncio
import json
from pathlib import Path
from app.models.search import (Platform, SearchRequest, SocialProfile)
from app.providers.base import BaseProvider

DATA_PATH = (Path(__file__).resolve().parents[1] / "data" / "profiles.json")


class LabProvider(BaseProvider):

    def __init__(self, platform: Platform, delay: float = 1.0):
        self._platform = platform
        self.delay = delay

    @property
    def platform(self) -> Platform:
        return self._platform
    
    async def search(self, request: SearchRequest) -> list[SocialProfile]:
        await asyncio.sleep(self.delay)

        content = await asyncio.to_thread(DATA_PATH.read_text, encoding = "utf-8")
        records = json.loads(content)

        profiles = []
        for record in records:

            if record["platform"] != self.platform.value:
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

            profiles.append(
                SocialProfile(
                    platform = self.platform,
                    username = record["username"],
                    display_name = (
                        f'{record["first_name"]} '
                        f'{record["last_name"]}'
                    ),
                    country = record["country"],
                    url = record["url"],
                    source = "synthetic_lab_dataset",
                    verified = False
                )
            )
        
        return profiles