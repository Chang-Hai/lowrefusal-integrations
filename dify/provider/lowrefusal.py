from dify_plugin import ModelProvider
from models._lowrefusal import validate_key


class LowRefusalProvider(ModelProvider):
    def validate_provider_credentials(self, credentials: dict) -> None:
        validate_key(credentials)
