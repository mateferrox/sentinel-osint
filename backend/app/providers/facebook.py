from app.models.search import Platform
from app.providers.lab import LabProvider

class FacebookProvider(LabProvider):

    def __init__(self):
        super().__init__(platform = Platform.FACEBOOK, delay = 1.5)