from dify_plugin import OAICompatLargeLanguageModel
from models._lowrefusal import API_BASE, validate_key


def chat_credentials(credentials: dict) -> dict:
    return {
        "api_key": credentials["api_key"].strip(),
        "endpoint_url": API_BASE,
        "mode": "chat",
        "function_calling_type": "tool_call",
        "stream_function_calling": "supported",
        "stream_mode_delimiter": "\n\n",
    }


class LowRefusalChatModel(OAICompatLargeLanguageModel):
    def _invoke(
        self, model, credentials, prompt_messages, model_parameters,
        tools=None, stop=None, stream=True, user=None,
    ):
        return super()._invoke(
            model, chat_credentials(credentials), prompt_messages, model_parameters,
            tools, stop, stream, user,
        )

    def validate_credentials(self, model, credentials):
        validate_key(credentials)

    def get_num_tokens(self, model, credentials, prompt_messages, tools=None):
        return super().get_num_tokens(
            model, chat_credentials(credentials), prompt_messages, tools
        )
