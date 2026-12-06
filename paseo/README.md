# LowRefusal Usage for Paseo

Check your prepaid API credit, account tier, concurrent requests and requests-per-minute limit from Paseo's Usage panel. Requires Paseo 0.11 or newer.

1. Extract the downloaded archive on the machine that runs the Paseo daemon.
2. Set `LOWREFUSAL_API_KEY` in the daemon's environment and restart the daemon. Use a key created in the [LowRefusal dashboard](https://lowrefusal.com/dashboard/keys).
3. Run `paseo plugin add /absolute/path/to/lowrefusal-paseo` or add the extracted directory in **Settings → Plugins**. Turn on **Enable plugins**, then open **Usage** and find LowRefusal.

The plugin discovers one account from the daemon environment and sends a read-only request to `https://lowrefusal.com/v1/me`. It does not inspect agent environment variables or session content. It does not persist the key, send prompts, start agents, or run inference. Configure the model provider of each agent separately.

[Setup guide](https://lowrefusal.com/docs/clients/paseo) · [Support](mailto:support@lowrefusal.com)
