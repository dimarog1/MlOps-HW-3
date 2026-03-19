# ДЗ 3 — Мониторинг и нагрузочное тестирование

## Что сделано

1. **Мониторинг** — подключён `prometheus-fastapi-instrumentator`, эндпоинт `/metrics` отдаёт метрики в формате Prometheus. Добавлена кастомная метрика `model_inference_duration_seconds` (гистограмма времени инференса).
2. **VictoriaMetrics + Grafana** — добавлены в `docker-compose.yml`, Grafana провиженена дашбордом с 4 панелями.
3. **Нагрузочное тестирование** — Locust с тремя сценариями (`locustfile.py`), описание и отчёт в `LOAD_TESTING.md`.

## Как запустить

```bash
poetry install

# 1. Поднять мониторинг (VictoriaMetrics + Grafana)
make monitoring-up

# 2. Запустить API
poetry run uvicorn app.api.main:app --host 0.0.0.0 --port 8000

# 3. Обучить модель (нужна для инференс-метрик)
curl -X POST http://localhost:8000/api/models/train \
  -H "Content-Type: application/json" \
  -d '{"model_type":"LogisticRegression","model_name":"test_model","dataset_name":"iris.csv","target_column":"target"}'

# 4. Запустить нагрузочный тест (web UI на http://localhost:8089)
make load-test
```

## Метрики

Эндпоинт `/metrics` отдаёт:

| Метрика | Описание | Для чего |
|---|---|---|
| `http_requests_total` | Счётчик запросов по handler/method/status | RPS, Error rate |
| `http_request_duration_highr_seconds` | Гистограмма латенси | p50/p95/p99 |
| `model_inference_duration_seconds` | Гистограмма времени инференса | Inference p50/p95 |

## Grafana дашборд

URL: http://localhost:3000 (admin / admin), Dashboards → MLOps → **MLOps API Monitoring**

4 панели:

- **RPS по эндпоинтам** — `rate(http_requests_total[1m])` по handler
- **Латенси p50/p95/p99** — `histogram_quantile` от `http_request_duration_highr_seconds`
- **Error rate** — процент 4xx+5xx от общего числа запросов
- **Время инференса p50/p95** — `histogram_quantile` от `model_inference_duration_seconds`

[Grafana Dashboard](grafana_dashboard.png)

## Нагрузочное тестирование

Подробное описание сценариев и отчёт — в [`LOAD_TESTING.md`](LOAD_TESTING.md).
