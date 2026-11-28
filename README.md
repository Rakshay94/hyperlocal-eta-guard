# Hyperlocal ETA Guard — Delivery Variance & Funnel Monitor

- **Project ID:** `P04` (Wave 1 — Data Analyst)
- **Mapped JDs:** JD-04 (Swiggy Data Analyst)
- **Security Policy:** [SECURITY.md](./SECURITY.md)

## Executive Problem Statement
Hyperlocal delivery zones experience ETA drift and checkout conversion drop-offs during weather events without unified funnel + SLA telemetry.

## Architecture
FastAPI + SQLite Zone ETA Window & Conversion Funnel + Live Open-Meteo Precipitation API + React/TypeScript/Zod UI

```mermaid
flowchart LR
  UI["TypeScript + React + Zod UI"] -->|"/api (X-Role RBAC)"| API["FastAPI Python Backend"]
  API -->|"Parameterized SQLite CTEs & Windows"| SQL["Domain Analytics Engine"]
  API -->|"Live Public API + Circuit Breaker"| EXT["External Telemetry / FX / DNS"]
```

## Quickstart
```bash
docker compose -f infra/docker-compose.yml up --build
```
Or locally:
```bash
uvicorn backend.main:app --reload
cd frontend && npm install && npm run dev
```

## Measured `/evals` Benchmarks (`python -m pytest evals/ -v`)
| Metric | Measured Result |
|---|---|
| Golden Scenarios (`evals/golden_cases.json`) | `32 / 32` (`100.0%`) |
| Schema Adherence (Pydantic + Zod) | `100.0%` |
| Latency `p50` / `p95` | `10.81 ms` / `12.18 ms` |
| Upstream Fallback Recovery | `100.0%` |
| Static Checks | `ruff check` & `tsc --noEmit` passed (`0` errors) |

## Interview Case-Study Talking Points
Connect zone-level ETA delta windows directly to checkout conversion rates and weather-correlated SLA breach alerts.
