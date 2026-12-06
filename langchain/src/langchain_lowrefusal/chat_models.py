"""Chat Completions for LowRefusal's hosted models."""

from typing import Literal

from langchain_core.utils import secret_from_env
from langchain_openai import ChatOpenAI
from pydantic import Field, SecretStr, field_validator

LOWREFUSAL_API_BASE = "https://lowrefusal.com/v1"
DEFAULT_MODEL = "lowrefusal/deepseek-v4.1-flash"


class ChatLowRefusal(ChatOpenAI):
    """Use LowRefusal with invoke, stream, and LangChain tool calling."""

    model_name: str = Field(default=DEFAULT_MODEL, alias="model")
    openai_api_base: Literal["https://lowrefusal.com/v1"] = Field(
        default=LOWREFUSAL_API_BASE, alias="base_url"
    )
    openai_api_key: SecretStr = Field(
        alias="api_key",
        default_factory=secret_from_env(
            "LOWREFUSAL_API_KEY",
            error_message="Set LOWREFUSAL_API_KEY or pass api_key to ChatLowRefusal.",
        ),
        validate_default=True,
    )
    use_responses_api: Literal[False] = False
    stream_usage: bool = True

    @field_validator("openai_api_key")
    @classmethod
    def check_api_key(cls, key: SecretStr) -> SecretStr:
        value = key.get_secret_value().strip()
        if not value or any(character.isspace() for character in value):
            raise ValueError("Provide a non-empty LowRefusal API key without internal whitespace.")
        return SecretStr(value)

    @property
    def lc_secrets(self) -> dict[str, str]:
        return {"openai_api_key": "LOWREFUSAL_API_KEY"}

    @classmethod
    def is_lc_serializable(cls) -> bool:
        return False

    @property
    def _llm_type(self) -> str:
        return "lowrefusal-chat"
