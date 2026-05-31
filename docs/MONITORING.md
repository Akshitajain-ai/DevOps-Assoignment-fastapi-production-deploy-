# Monitoring Setup Guide

---

## Built-in Monitoring

### Health Check Endpoints

| Endpoint | Purpose | Frequency |
|----------|---------|-----------|
| `GET /health` | Full status (DB + Redis + uptime) | Every 30s (Docker) |
| `GET /health/live` | Liveness probe | Every 30s (Docker) |
| `GET /health/ready` | Readiness probe | On-demand |

### Docker Health Checks

All containers have built-in health checks configured in `docker-compose.yml`:

```bash
# Check all container health statuses
docker compose ps

# View health check logs for a specific container
docker inspect --format='{{json .State.Health}}' fastapi_app | python -m json.tool
```

---

## Logging Strategy

### Application Logs

The application uses **structured logging** with the following format:

```
2024-01-15 10:30:45 | INFO     | app.access | GET /api/v1/items 200 15.23ms
```

**Log fields**: timestamp, level, logger name, method, path, status, duration.

### View Logs

```bash
# Follow all logs
docker compose logs -f

# Follow specific service
docker compose logs -f api
docker compose logs -f nginx
docker compose logs -f db

# Last 100 lines
docker compose logs --tail=100 api

# Filter errors
docker compose logs api 2>&1 | grep "ERROR"
```

### Log Levels

| Level | When Used |
|-------|-----------|
| `DEBUG` | Detailed info (dev only) |
| `INFO` | Request logs, startup/shutdown |
| `WARNING` | Cache failures, recoverable issues |
| `ERROR` | Database errors, unhandled exceptions |

Set via `LOG_LEVEL` environment variable.

---

## Container Resource Monitoring

### Docker Stats (Built-in)

```bash
# Real-time resource usage
docker stats

# One-shot snapshot
docker stats --no-stream
```

Output shows: CPU %, Memory usage, Network I/O, Disk I/O.

### Check Disk Usage

```bash
# Docker disk usage
docker system df

# Volume sizes
docker volume ls
docker volume inspect pg_data
```

---

## Optional: Advanced Monitoring Stack

For production environments, consider adding Prometheus + Grafana:

### Architecture

```
FastAPI App → /metrics endpoint → Prometheus (scrape) → Grafana (visualize)
```

### Quick Setup (Add to docker-compose.yml)

```yaml
# Add these services to docker-compose.yml if needed:

  prometheus:
    image: prom/prometheus:latest
    container_name: prometheus
    restart: unless-stopped
    volumes:
      - ./monitoring/prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus_data:/prometheus
    ports:
      - "9090:9090"
    networks:
      - app-network

  grafana:
    image: grafana/grafana:latest
    container_name: grafana
    restart: unless-stopped
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
    volumes:
      - grafana_data:/var/lib/grafana
    ports:
      - "3000:3000"
    depends_on:
      - prometheus
    networks:
      - app-network
```

> **Note**: This is optional and not included in the main `docker-compose.yml` to keep the deployment lightweight.

---

## Alerts & Notifications

### Simple Health Check Cron

```bash
# Add to crontab: check health every 5 minutes
*/5 * * * * curl -sf http://localhost/health | grep -q '"status":"healthy"' || echo "UNHEALTHY at $(date)" >> /var/log/app-health.log
```

### Uptime Monitoring (Free External Services)

| Service | Free Tier |
|---------|-----------|
| [UptimeRobot](https://uptimerobot.com) | 50 monitors, 5-min interval |
| [Freshping](https://freshping.io) | 50 checks, 1-min interval |
| [Healthchecks.io](https://healthchecks.io) | 20 checks, cron monitoring |
