# LowRefusal for Orca

The LowRefusal sidebar shows the live model catalog, checks a LowRefusal API key and saves it through Orca's encrypted secret store. Orca requires an OS keyring to save secrets. Account checks do not run inference. Configure your coding client's provider separately using the model ID shown in the sidebar.

1. Install Orca 1.4.276 or later and open the desktop app.
2. Download and extract `lowrefusal-orca.zip` to a folder that can remain in place.
3. Run `orca plugin dev load /path/to/lowrefusal-orca` and review Orca's permission prompt. Open the **LowRefusal** sidebar tab.
4. To give a supported Orca-launched agent access to the public model catalog, enable **lowrefusal** under **Settings → MCP servers → From plugins**. The MCP server provides `list_models` and uses no API key.

[Setup guide](https://lowrefusal.com/docs/clients/orca) · [Get an API key](https://lowrefusal.com/dashboard/keys)
