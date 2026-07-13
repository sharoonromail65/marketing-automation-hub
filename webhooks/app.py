"""Webhook receivers for marketing automation hub (n8n / Zapier compatible)."""

from __future__ import annotations

from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Marketing Automation Hub", version="1.0.0")

AUDIT_LOG: list[dict] = []


class CampaignTrigger(BaseModel):
    campaign_id: str
    client_name: str
    channel: str = Field(pattern="^(email|sms|paid-social|webhook)$")
    budget_usd: float = Field(ge=0)
    launch_at: str


class LeadCapture(BaseModel):
    email: str
    source: str
    list_id: str
    tags: list[str] = Field(default_factory=list)


class AbandonedCart(BaseModel):
    shop_domain: str
    customer_email: str
    cart_total_usd: float = Field(ge=0)
    sku_list: list[str] = Field(default_factory=list)


def _log(event_type: str, payload: dict) -> dict:
    record = {
        "id": f"evt_{len(AUDIT_LOG) + 1}",
        "event_type": event_type,
        "received_at": datetime.now(timezone.utc).isoformat(),
        "payload": payload,
    }
    AUDIT_LOG.insert(0, record)
    return record


@app.get("/health")
def health():
    return {"status": "ok", "events": len(AUDIT_LOG)}


@app.post("/hooks/campaign-launch")
def campaign_launch(body: CampaignTrigger):
    if body.budget_usd > 50000:
        raise HTTPException(status_code=400, detail="Budget exceeds automation guardrail")
    record = _log("campaign_launch", body.model_dump())
    return {
        "ok": True,
        "queued": True,
        "workflow": "campaign-budget-sync",
        "record_id": record["id"],
    }


@app.post("/hooks/lead-capture")
def lead_capture(body: LeadCapture):
    if "@" not in body.email:
        raise HTTPException(status_code=400, detail="Invalid email")
    record = _log("lead_capture", body.model_dump())
    return {
        "ok": True,
        "subscribed": True,
        "workflow": "lead-nurture-sequence",
        "record_id": record["id"],
    }


@app.post("/hooks/abandoned-cart")
def abandoned_cart(body: AbandonedCart):
    if body.cart_total_usd < 10:
        raise HTTPException(status_code=400, detail="Cart below minimum recovery threshold")
    record = _log("abandoned_cart", body.model_dump())
    return {
        "ok": True,
        "recovery_email_scheduled": True,
        "workflow": "cart-recovery-drip",
        "record_id": record["id"],
    }


@app.get("/hooks/events")
def recent_events():
    return {"count": len(AUDIT_LOG), "events": AUDIT_LOG[:25]}
