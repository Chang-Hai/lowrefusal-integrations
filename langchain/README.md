# LowRefusal for LangChain

`ChatLowRefusal` connects LangChain applications to the LowRefusal Chat Completions API. It supports sync and async chat, streaming, token usage metadata, and tool calling on supported models.

## Install

```bash
python -m pip install langchain-lowrefusal
```

The package requires Python 3.11 or later. To install from a checkout, run `python -m pip install ./langchain` from the repository root.

## Get a key and send a request

Create a key under **Dashboard → API Keys**. Set `LOWREFUSAL_API_KEY` in your shell or secret manager. Live requests use your LowRefusal API credits. [Create a key](https://lowrefusal.com/dashboard/keys) · [Models and prices](https://lowrefusal.com/pricing)

```python
from langchain_lowrefusal import ChatLowRefusal

chat = ChatLowRefusal(model="lowrefusal/deepseek-v4.1-flash", max_tokens=120)
reply = chat.invoke("List three checks before sending a sales report.")
print(reply.content)
print(reply.usage_metadata)
```

Use `chat.stream(...)` for incremental output, or `ainvoke` and `astream` from async code.

## Bind a tool

```python
def calculate_total(quantity: int, unit_price_cents: int) -> int:
    """Calculate a line total in cents."""
    return quantity * unit_price_cents

with_tools = chat.bind_tools([calculate_total])
reply = with_tools.invoke("Use the tool to calculate the total for 3 items at 499 cents each.")
print(reply.tool_calls)
```

This returns tool calls to the application. Your application decides when to execute each tool and can send the result back as a LangChain `ToolMessage`.

The integration sends the key, chat messages and any selected tool definitions and results to `https://lowrefusal.com/v1`. [LowRefusal API documentation](https://lowrefusal.com/docs) · [Privacy policy](https://lowrefusal.com/legal/privacy)
