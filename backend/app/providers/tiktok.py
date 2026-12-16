from app.models.search import Platform
from app.providers.lab import LabProvider

class TikTokProvider(LabProvider):

    def __init__(self):
        super().__init__(platform = Platform.TIKTOK, delay = 1.0)