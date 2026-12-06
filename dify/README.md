# LowRefusal for Dify

Use DeepSeek V4.1 Flash and GLM-5.3 as Dify model providers. Both accept tool calls. DeepSeek also accepts image inputs. Dify sends inference traffic over the OpenAI Chat Completions protocol.

1. Install the `lowrefusal.difypkg` file from the Dify Plugins screen using **Install from Local Package**. This first-party download requires a Dify deployment that permits locally packaged plugins.
2. Open **Settings → Model Provider → LowRefusal** and enter a key from [LowRefusal API Keys](https://lowrefusal.com/dashboard/keys). Credential verification does not consume inference credits.
3. Choose a LowRefusal model in an LLM node and run a short test. Normal inference uses your LowRefusal API balance.

## Connection requirements

The Dify server must reach `https://lowrefusal.com` over HTTPS (port 443). You'll need a LowRefusal API key and available inference credits to run a workflow.

[Source repository](https://github.com/Chang-Hai/lowrefusal-integrations) · [Setup guide](https://lowrefusal.com/docs/clients/dify) · [Live model prices](https://lowrefusal.com/pricing) · [Support](mailto:support@lowrefusal.com)
