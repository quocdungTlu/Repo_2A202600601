# Deployment Information

> **Student:** Luong Quoc Dung — 2A202600601
> **Date:** 2026-06-12

---

## Public URL

```
https://day12-agent-2a202600601-production.up.railway.app
```

## Platform

**Railway** — DOCKERFILE builder, multi-stage Python 3.11-slim

- Project: `day12-agent-2A202600601`
- App: **MediLich** — Prescription Scanner Agent
- Region: US West 2
- Status: Online

---

## Test Commands

### Health Check

```bash
curl https://day12-agent-2a202600601-production.up.railway.app/health
```

**Expected output:**
```json
{
  "status": "ok",
  "version": "1.0.0",
  "environment": "production",
  "uptime_seconds": 1401.0,
  "total_requests": 4,
  "checks": {"llm": "mock", "ocr": "mock"},
  "timestamp": "2026-06-12T09:36:10.330587+00:00"
}
```

### Readiness Check

```bash
curl https://day12-agent-2a202600601-production.up.railway.app/ready
```

**Expected output:** `{"ready":true}`

### Auth Required (no key → 401)

```bash
curl -X POST https://day12-agent-2a202600601-production.up.railway.app/parse \
  -H "Content-Type: application/json" \
  -d '{"raw_text": "Amoxicillin 500mg 1 vien x 3 lan/ngay"}'
```

**Expected:** HTTP **401** `{"detail":"Invalid or missing API key..."}`

### Parse Prescription (with API key → 200)

```bash
curl -X POST https://day12-agent-2a202600601-production.up.railway.app/parse \
  -H "X-API-Key: $AGENT_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"raw_text": "Amoxicillin 500mg 1 vien x 3 lan/ngay sau an 7 ngay\nParacetamol 500mg 1 vien x 2 lan/ngay khi sot 5 ngay"}'
```

**Expected:** HTTP **200** — JSON với `lines`, `issues`, `schedule`, `schedule_by_date`

### Rate Limiting Test (10 req/min)

```bash
for i in $(seq 1 12); do
  STATUS=$(curl -s -o /dev/null -w "%{http_code}" -X POST \
    https://day12-agent-2a202600601-production.up.railway.app/parse \
    -H "X-API-Key: $AGENT_API_KEY" -H "Content-Type: application/json" \
    -d "{\"raw_text\":\"test $i\"}")
  echo "Request $i: HTTP $STATUS"
done
```

**Expected:** Requests 1-10 → HTTP 200, từ 11+ → HTTP 429

---

## Environment Variables Set

| Variable | Value |
|----------|-------|
| `PORT` | `8000` |
| `ENVIRONMENT` | `production` |
| `APP_NAME` | `MediLich` |
| `AGENT_API_KEY` | *(secret)* |
| `JWT_SECRET` | *(secret)* |
| `RATE_LIMIT_PER_MINUTE` | `10` |
| `DAILY_BUDGET_USD` | `5.0` |
| `VIETOCR_URL` | *(mock, sidecar optional)* |
