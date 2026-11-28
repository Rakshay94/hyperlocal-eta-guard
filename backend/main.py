from __future__ import annotations

import os
import sqlite3
import time
from datetime import UTC, datetime
from typing import Literal

import httpx
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Hyperlocal ETA Guard — Delivery Variance & Funnel Monitor", version="0.1.0")


class ZoneOrder(BaseModel):
    order_id: str = Field(..., min_length=1, max_length=64)
    zone: str = Field(..., min_length=1, max_length=64)
    promised_mins: float = Field(..., gt=0)
    actual_mins: float = Field(..., ge=0)
    cart_viewed: int = Field(default=1, ge=1)
    checked_out: int = Field(default=1, ge=0)


class MonitorRequest(BaseModel):
    orders: list[ZoneOrder]


class ZoneStatus(BaseModel):
    order_id: str
    zone: str
    eta_delta_mins: float
    zone_avg_eta_delta: float
    rain_mm: float
    status: Literal["SLA_MET", "ETA_DRIFT", "SEVERE_BREACH"]


class MonitorResponse(BaseModel):
    total_orders: int
    conversion_rate_pct: float
    weather_source: str
    zones: list[ZoneStatus]
    latency_ms: float


def fetch_blr_rain() -> tuple[float, str]:
    try:
        with httpx.Client(timeout=1.5) as client:
            r = client.get(
                "https://api.open-meteo.com/v1/forecast", params={"latitude": 12.9716, "longitude": 77.5946, "current": "precipitation"}
            )
            r.raise_for_status()
            return float(r.json().get("current", {}).get("precipitation", 0.0)), "live_open_meteo"
    except Exception:
        return 0.0, "circuit_breaker_fallback"


def analyze_eta(req: MonitorRequest) -> MonitorResponse:
    t0 = time.perf_counter()
    rain, wx_src = fetch_blr_rain()
    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()
    cur.execute("CREATE TABLE orders (id TEXT, zone TEXT, prom REAL, act REAL, viewed INTEGER, chk INTEGER)")
    for o in req.orders:
        cur.execute(
            "INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?)",
            (o.order_id, o.zone, o.promised_mins, o.actual_mins, o.cart_viewed, o.checked_out),
        )
    rows = cur.execute("SELECT id, zone, ROUND(act - prom, 2), ROUND(AVG(act - prom) OVER (PARTITION BY zone), 2) FROM orders").fetchall()
    agg = cur.execute("SELECT COALESCE(SUM(chk), 0), COALESCE(SUM(viewed), 1) FROM orders").fetchone()
    conn.close()

    zones: list[ZoneStatus] = []
    for oid, z, delta, zavg in rows:
        d = float(delta)
        st: Literal["SLA_MET", "ETA_DRIFT", "SEVERE_BREACH"] = "SEVERE_BREACH" if d >= 10.0 else ("ETA_DRIFT" if d > 0 else "SLA_MET")
        zones.append(ZoneStatus(order_id=oid, zone=z, eta_delta_mins=d, zone_avg_eta_delta=float(zavg), rain_mm=rain, status=st))
    conv = round((int(agg[0]) / max(1, int(agg[1]))) * 100.0, 2)
    return MonitorResponse(
        total_orders=len(zones),
        conversion_rate_pct=conv,
        weather_source=wx_src,
        zones=zones,
        latency_ms=round((time.perf_counter() - t0) * 1000.0, 2),
    )


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": os.getenv("SERVICE_NAME", "hyperlocal-eta-guard"), "ts": datetime.now(UTC).isoformat()}


@app.post("/monitor", response_model=MonitorResponse)
def monitor(req: MonitorRequest, x_role: str = Header(default="product_analyst")) -> MonitorResponse:
    if x_role not in {"product_analyst", "ops_lead", "admin"}:
        raise HTTPException(status_code=403, detail="Insufficient RBAC scope.")
    return analyze_eta(req)


@app.get("/sample")
def sample() -> MonitorResponse:
    return analyze_eta(
        MonitorRequest(
            orders=[
                ZoneOrder(order_id="ORD-1", zone="Koramangala", promised_mins=15, actual_mins=14, cart_viewed=1, checked_out=1),
                ZoneOrder(order_id="ORD-2", zone="Koramangala", promised_mins=15, actual_mins=28, cart_viewed=1, checked_out=0),
            ]
        )
    )
