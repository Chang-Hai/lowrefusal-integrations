# Turn a sales CSV into a weekly report in n8n

Import the [workflow JSON](workflow.json) and run it manually with the included [synthetic sales CSV](sample-sales.csv). The workflow calculates totals in n8n and asks LowRefusal for a short commentary.

## Run the example

1. In n8n, open a new workflow and choose **Import from File**. Select `workflow.json`.
2. Open **Write commentary with LowRefusal**. Create a **Header Auth** credential with the name `Authorization` and the value `Bearer YOUR_LOWREFUSAL_API_KEY`. Use a key from your dashboard and select the credential in the node. [API keys](https://lowrefusal.com/dashboard/keys)
3. Click **Execute workflow**. The sample is already in **Paste sales CSV**. To use your own, replace that node's `salesCsv` value and keep the same four columns.
4. Open **Return weekly report** to see the verified fields and the generated `suggested_commentary`.

| Field | Expected value |
| --- | --- |
| Revenue | $122.36 |
| Units | 23 |
| Leading product by revenue | Notebook |
| Leading product revenue | $69.86 |

The workflow totals revenue in integer cents. Each `revenue_usd` cell is the entire line's revenue. Use nonnegative whole units, USD values with at most two decimal places, and one line per record. Product names containing commas need CSV quotes. Invalid rows stop the run before the API call.

The HTTP node uses `lowrefusal/deepseek-v4.1-flash` and sends the four calculated fields, including the leading product name. Keep the full CSV and sensitive labels out of shared demos. The model call uses inference credit, and the credential stays in n8n. [Client setup](https://lowrefusal.com/docs/clients/n8n) · [Model pricing](https://lowrefusal.com/pricing) · [Privacy](https://lowrefusal.com/legal/privacy)
