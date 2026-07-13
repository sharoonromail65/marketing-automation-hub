# Marketing Automation Hub

![Automation flow](screenshots/automation-flow.png)

n8n workflow exports plus FastAPI webhook receivers for campaign launches, lead capture, and cart recovery automations.

**Stack:** Python, FastAPI, n8n (JSON workflows)

## Quick start

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn webhooks.app:app --reload --port 5100
```

Import JSON files from `workflows/` into n8n and point HTTP nodes at `http://localhost:5100/hooks/...`.

## Webhook endpoints

| Endpoint | Purpose |
|----------|---------|
| `POST /hooks/campaign-launch` | Queue paid campaign with budget guardrails |
| `POST /hooks/lead-capture` | Subscribe lead and start nurture sequence |
| `POST /hooks/abandoned-cart` | Schedule cart recovery email |
| `GET /hooks/events` | Inspect recent automation audit log |

## Sample requests

```bash
curl -X POST http://localhost:5100/hooks/lead-capture ^
  -H "Content-Type: application/json" ^
  -d "{\"email\":\"buyer@example.com\",\"source\":\"landing-page\",\"list_id\":\"agency-nurture\",\"tags\":[\"woocommerce\"]}"
```

## Workflows

- `workflows/campaign-budget-sync.json` — campaign launch validation and team alerts
- `workflows/lead-nurture-sequence.json` — delayed welcome email after signup
- `workflows/cart-recovery-drip.json` — abandoned cart recovery for e-commerce clients
