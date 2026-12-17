from app.models.search import Platform
from app.providers.lab import LabProvider

class YouTubeProvider(LabProvider):

    def __init__(self):
        super().__init__(platform = Platform.YOUTUBE, delay = 1.0)