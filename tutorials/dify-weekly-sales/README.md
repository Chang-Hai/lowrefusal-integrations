# Turn a sales CSV into a weekly summary in Dify

Use a small workflow to turn four synthetic sales rows into a report for a team update. The workflow takes CSV text, calls DeepSeek through LowRefusal, and returns the summary as a string.

## Set up the model

1. Install the [LowRefusal Dify package](https://lowrefusal.com/integrations/lowrefusal.difypkg) from **Plugins → Install from Local Package** in a workspace that allows local packages.
2. Open **Settings → Model Provider → LowRefusal**. Add a key from [LowRefusal API Keys](https://lowrefusal.com/dashboard/keys). For model usage, the key's account needs available inference credits. [Dify provider setup](https://lowrefusal.com/docs/clients/dify)

## Import and run

1. In Dify Studio, choose **Import DSL** and select [workflow.yml](workflow.yml).
2. Open the **Write the weekly summary** node. Confirm it points to **LowRefusal → DeepSeek V4.1 Flash 1017** using your saved provider credential.
3. Select **Run** and paste the contents of [sample-sales.csv](sample-sales.csv) into **Sales CSV**.
4. Open the **Return the report** output and check the three totals against the CSV. For this sample, the expected numbers are **$122.36 in revenue**, **23 units**, and **Notebook** as the top product by revenue at **$69.86**.
5. Check **Usage** in your LowRefusal dashboard to see the model and metered usage for your run. [Usage dashboard](https://lowrefusal.com/dashboard/usage)

The CSV has one row per line item. Each `revenue_usd` value is the revenue for that entire row. When you adapt the workflow for a report used in accounting or decisions, compute the totals in your source system or a Dify Code node and ask the model to summarize the verified figures.

Use the included synthetic CSV for demos. Workflow input is sent to LowRefusal when you run the LLM node. [Privacy policy](https://lowrefusal.com/legal/privacy)

## Verification

The import file and sample were run in Dify Community Edition 1.20.0 against an isolated HTTPS fixture. The test checked import, CSV interpolation, streaming, and workflow output. The expected sales totals above were calculated independently from the sample CSV. [Dify CI run](https://github.com/Chang-Hai/lowrefusal-integrations/actions/runs/47697246205)
