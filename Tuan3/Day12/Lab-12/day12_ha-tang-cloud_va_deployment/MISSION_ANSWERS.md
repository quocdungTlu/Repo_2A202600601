# Day 12 Lab — Mission Answers

> **Student:** Luong Quoc Dung — 2A202600601
> **Date:** 2026-06-12

---

## Part 1: Localhost vs Production

### Exercise 1.1: Anti-patterns found in `develop/app.py`

1. **Hardcoded API key** — `OPENAI_API_KEY = "sk-..."` viết thẳng trong code; bất kỳ ai đọc code/git history đều lấy được key.
2. **Port cố định** — `app.run(port=8000)` không đọc từ env; không thể thay đổi khi deploy trên platform dùng `$PORT` dynamic.
3. **Debug mode luôn bật** — `debug=True` hard-code; leak stack trace ra ngoài, chậm hơn, không an toàn.
4. **Không có health check** — platform (Railway, Render, k8s) không biết container còn sống hay không → không thể auto-restart.
5. **Không có graceful shutdown** — khi SIGTERM, process chết ngay; request đang xử lý bị drop.
6. **Logging bằng `print()`** — không có timestamp, level, structured format; không thể parse bằng log aggregator.

### Exercise 1.3: Comparison table

| Feature | Develop | Production | Tại sao quan trọng? |
|---------|---------|------------|---------------------|
| Config | Hardcode trong code | Env vars (12-Factor) | Không leak secret, dễ thay đổi mỗi môi trường |
| Health check | Không có | `GET /health` + `/ready` | Platform biết khi nào restart container |
| Logging | `print()` | JSON structured (`{"ts":"...","lvl":"..."}`) | Parsable bởi ELK/Datadog, có correlation ID |
| Shutdown | Đột ngột (SIGKILL) | Graceful — handle SIGTERM, finish in-flight requests | Tránh drop request, đóng DB connection clean |
| Debug mode | `debug=True` | `debug=False` (từ env) | Tắt stack trace leak, tăng performance |

---

## Part 2: Docker

### Exercise 2.1: Dockerfile questions

1. **Base image:** `python:3.11-slim` — bản minimal của Python 3.11, không có các tool không cần thiết.
2. **Working directory:** `/build` (builder stage), `/app` (runtime stage).
3. **Tại sao COPY requirements.txt trước:** Docker layer cache — nếu `requirements.txt` không đổi thì `pip install` không chạy lại khi rebuild. Tiết kiệm thời gian khi chỉ thay đổi code.
4. **CMD vs ENTRYPOINT:** `CMD` có thể override khi `docker run`; `ENTRYPOINT` cố định phần không đổi. Dùng `CMD` cho flexibility trong dev/test.

### Exercise 2.3: Image size comparison

| Stage | Kỹ thuật | Kết quả |
|-------|----------|---------|
| Single-stage | Tất cả trong 1 layer | ~800 MB |
| Multi-stage | Builder (có gcc) → Runtime (chỉ binary + packages) | ~180 MB |
| Chênh lệch | — | ~78% nhỏ hơn |

Multi-stage build bỏ qua: gcc, build tools, source cache, `__pycache__` từ builder.

---

## Part 3: Cloud Deployment

### Exercise 3.1: Railway deployment

- **URL:** `https://day12-agent-2a202600601-production.up.railway.app`
- **Platform:** Railway — DOCKERFILE builder
- **Deploy command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT --workers 2`
- **Health check:** `/health` — HTTP 200

**Test results:**
```
GET /health          → 200 {"status":"ok","uptime_seconds":1401.0}
GET /ready           → 200 {"ready":true}
POST /parse (no key) → 401 {"detail":"Invalid or missing API key..."}
POST /parse (key OK) → 200 {"lines":[...],"schedule":[...],...}
```

### Exercise 3.2: render.yaml vs railway.toml

| Field | railway.toml | render.yaml |
|-------|-------------|-------------|
| Builder | `builder = "DOCKERFILE"` | `type: web` + GitHub deploy |
| Start cmd | `startCommand = "uvicorn..."` | `startCommand: uvicorn...` |
| Health check | `healthcheckPath = "/health"` | `healthCheckPath: /health` |
| Env vars | `railway variables set KEY=val` | Dashboard hoặc `envVars` trong yaml |

Render tích hợp GitHub trigger deploy tự động; Railway có CLI mạnh hơn cho deploy thủ công.

---

## Part 4: API Security

### Exercise 4.1–4.3: Test results

```bash
# No key → 401
POST /parse  →  401 {"detail":"Invalid or missing API key..."}

# With key → 200
POST /parse -H "X-API-Key: xxx"  →  200 {...}

# Rate limit: 10 req/min
Requests 1-10  → 200
Request 11+    → 429 {"detail":"Rate limit exceeded: 10 req/min"}
               Headers: Retry-After: 60
```

### Exercise 4.4: Cost guard implementation

Dùng **daily budget** thay vì monthly để đơn giản hơn (không cần Redis):

```python
_daily_cost = 0.0
_cost_reset_day = time.strftime("%Y-%m-%d")

def check_and_record_cost(input_tokens, output_tokens):
    global _daily_cost, _cost_reset_day
    today = time.strftime("%Y-%m-%d")
    if today != _cost_reset_day:        # reset mỗi ngày
        _daily_cost = 0.0
        _cost_reset_day = today
    if _daily_cost >= settings.daily_budget_usd:
        raise HTTPException(503, "Daily budget exhausted.")
    cost = (input_tokens/1000)*0.00015 + (output_tokens/1000)*0.0006
    _daily_cost += cost
```

Trade-off: in-memory → reset khi restart. Production nên dùng Redis cho persistent tracking.

---

## Part 5: Scaling & Reliability

### Exercise 5.1: Health vs Readiness

- **`/health` (liveness):** Đơn giản — container còn sống. Platform restart nếu fail.
- **`/ready` (readiness):** Check xem app đã init xong chưa. Load balancer không gửi traffic cho pod chưa ready.

```python
@app.get("/health")
def health():
    return {"status": "ok", "uptime_seconds": round(time.time() - START_TIME, 1)}

@app.get("/ready")
def ready():
    if not _is_ready:           # set True sau khi init xong
        raise HTTPException(503, "Not ready")
    return {"ready": True}
```

### Exercise 5.2: Graceful shutdown

```python
def _handle_signal(signum, _frame):
    logger.info(json.dumps({"event": "signal", "signum": signum}))
    # uvicorn.timeout_graceful_shutdown=30 đảm bảo
    # finish in-flight requests trước khi tắt

signal.signal(signal.SIGTERM, _handle_signal)
```

`uvicorn` với `timeout_graceful_shutdown=30` → chờ tối đa 30 giây cho requests hoàn thành trước khi exit.

### Exercise 5.3: Stateless design

MediLich stateless by design:
- Mỗi `/scan` và `/parse` request là độc lập — không cần session/history
- Rate limit window dùng in-memory (có thể chuyển sang Redis khi scale)
- Khi scale ra N instances, mỗi request xử lý độc lập

### Exercise 5.4–5.5: Load balancing

```yaml
# docker-compose scale
docker compose up --scale agent=3
```

Nginx phân tán round-robin; nếu 1 instance die → health check fail → Nginx loại ra khỏi pool tự động.

---

## Part 6: Final Project — MediLich

### Architecture

```
Client
  │
  ▼
FastAPI (MediLich)
  ├── POST /scan   → VietOCR sidecar → LLM parse → validate → schedule
  ├── POST /parse  → LLM parse → validate → schedule
  ├── GET  /health → liveness
  └── GET  /ready  → readiness
```

### Production features implemented

| Feature | Implementation |
|---------|---------------|
| Auth | `app/auth.py` — `X-API-Key` header check |
| Rate limiting | `app/rate_limiter.py` — sliding window 10 req/min |
| Cost guard | `app/cost_guard.py` — daily budget $5 |
| Config | `app/config.py` — 100% từ env vars |
| Logging | JSON structured `{"event":...,"ms":...}` |
| Graceful shutdown | SIGTERM handler + uvicorn timeout |
| Health check | `/health` (liveness) + `/ready` (readiness) |
| Docker | Multi-stage, non-root user, HEALTHCHECK |
| Deploy | Railway — public URL hoạt động |

### What MediLich does

Cho bệnh nhân lần đầu không đọc được đơn thuốc bác sĩ:
- Upload ảnh đơn thuốc (VietOCR) hoặc nhập text
- AI parse → structured drug schedule
- Validate: cảnh báo liều bất thường (Amoxicillin 1x/day)
- Trả về lịch uống thuốc theo ngày/giờ
