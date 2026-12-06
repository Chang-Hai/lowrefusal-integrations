import asyncio
import json

import httpx
import pytest
from langchain_core.messages import AIMessage
from pydantic import ValidationError

from langchain_lowrefusal import ChatLowRefusal

MODEL = "lowrefusal/deepseek-v4.1-flash"
KEY = "lowrefusal-test-placeholder"
USAGE = {"prompt_tokens": 12, "completion_tokens": 4, "total_tokens": 16}
OUTPUT = "Report ready."


def invoice_total(items: int, cents: int) -> int:
    """Calculate a line total in cents."""
    return items * cents


@pytest.fixture
def endpoint(monkeypatch):
    monkeypatch.setenv("LOWREFUSAL_API_KEY", KEY)
    monkeypatch.setenv("OPENAI_API_KEY", "unrelated-openai-placeholder")
    monkeypatch.setenv("OPENAI_API_BASE", "https://unused.example/v1")
    monkeypatch.setenv("OPENAI_BASE_URL", "https://unused.example/v1")
    monkeypatch.delenv("OPENAI_PROXY", raising=False)
    seen = []

    def send(request: httpx.Request) -> httpx.Response:
        assert str(request.url) == "https://lowrefusal.com/v1/chat/completions"
        assert request.headers["Authorization"] == f"Bearer {KEY}"
        payload = json.loads(request.content)
        seen.append(payload)
        assert payload["model"] == MODEL
        common = {"id": "chatcmpl-fixture", "created": 1, "model": MODEL}
        if payload.get("stream"):
            assert payload["stream_options"] == {"include_usage": True}
            chunks = [
                {"choices": [{"index": 0, "delta": {"role": "assistant", "content": OUTPUT},
                              "finish_reason": None}]},
                {"choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}]},
                {"choices": [], "usage": USAGE},
            ]
            events = "".join(
                "data: " + json.dumps({**common, "object": "chat.completion.chunk", **chunk}) + "\n\n"
                for chunk in chunks
            )
            return httpx.Response(
                200, content=events + "data: [DONE]\n\n",
                headers={"Content-Type": "text/event-stream"},
            )

        role = {"role": "assistant", "content": OUTPUT}
        reason = "stop"
        if payload.get("tools"):
            assert payload["tools"][0]["function"]["name"] == "invoice_total"
            reason = "tool_calls"
            role.update(content=None, tool_calls=[{
                "id": "call_total",
                "type": "function",
                "function": {"name": "invoice_total", "arguments": '{"items":3,"cents":499}'},
            }])
        return httpx.Response(200, json={
            **common, "object": "chat.completion", "usage": USAGE,
            "choices": [{"index": 0, "message": role, "finish_reason": reason}],
        })

    return httpx.MockTransport(send), seen


def test_model_reads_lowrefusal_credentials_and_returns_usage(endpoint):
    transport, seen = endpoint
    with httpx.Client(transport=transport) as client:
        chat = ChatLowRefusal(http_client=client)
        reply = chat.invoke("Summarize this sales report.")
    assert isinstance(reply, AIMessage)
    assert reply.content == OUTPUT
    assert reply.usage_metadata["total_tokens"] == 16
    assert seen[0]["messages"][0]["role"] == "user"
    assert KEY not in repr(chat)


def test_stream_preserves_text_and_usage(endpoint):
    transport, _ = endpoint
    with httpx.Client(transport=transport) as client:
        chunks = list(ChatLowRefusal(http_client=client).stream("Summarize this sales report."))
    assert "".join(chunk.content for chunk in chunks) == OUTPUT
    assert [chunk.usage_metadata["total_tokens"] for chunk in chunks if chunk.usage_metadata] == [16]


def test_bind_tools_parses_arguments(endpoint):
    transport, _ = endpoint
    with httpx.Client(transport=transport) as client:
        reply = ChatLowRefusal(http_client=client).bind_tools([invoice_total]).invoke("Calculate the line total.")
    assert reply.tool_calls == [{
        "name": "invoice_total", "args": {"items": 3, "cents": 499},
        "id": "call_total", "type": "tool_call",
    }]


def test_async_invoke_and_stream(endpoint):
    transport, _ = endpoint

    async def run():
        async with httpx.AsyncClient(transport=transport) as client:
            chat = ChatLowRefusal(http_async_client=client)
            reply = await chat.ainvoke("Summarize this sales report.")
            chunks = [chunk async for chunk in chat.astream("Summarize again.")]
        assert reply.content == OUTPUT
        assert "".join(chunk.content for chunk in chunks) == OUTPUT

    asyncio.run(run())


def test_does_not_use_openai_key_as_fallback(monkeypatch):
    monkeypatch.delenv("LOWREFUSAL_API_KEY", raising=False)
    monkeypatch.setenv("OPENAI_API_KEY", "unrelated-openai-placeholder")
    with pytest.raises(ValueError, match="LOWREFUSAL_API_KEY"):
        ChatLowRefusal()


@pytest.mark.parametrize("kwargs", [
    {"api_key": ""},
    {"api_key": "api key"},
    {"api_key": "fixture", "base_url": "https://unused.example/v1"},
    {"api_key": "fixture", "use_responses_api": True},
])
def test_rejects_invalid_settings(kwargs):
    with pytest.raises(ValidationError):
        ChatLowRefusal(**kwargs)
