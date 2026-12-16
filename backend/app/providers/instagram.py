from app.models.search import Platform
from app.providers.lab import LabProvider

class InstagramProvider(LabProvider):

    def __init__(self):
        super().__init__(platform = Platform.INSTAGRAM, delay = 2.0)