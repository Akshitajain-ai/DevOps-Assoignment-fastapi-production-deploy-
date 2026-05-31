# 🚀 FastAPI Production Deployment

A production-ready FastAPI application with PostgreSQL, Redis, NGINX reverse proxy, Docker Compose orchestration, and GitHub Actions CI/CD pipeline.

---

## 📋 Table of Contents

- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Quick Start (Windows)](#quick-start-windows)
- [API Endpoints](#api-endpoints)
- [Environment Variables](#environment-variables)
- [Docker Services](#docker-services)
- [CI/CD Pipeline](#cicd-pipeline)
- [SSL Configuration](#ssl-configuration)
- [Security Measures](#security-measures)
- [Backup & Restore](#backup--restore)
- [Monitoring](#monitoring)
- [Deployment to VPS](#deployment-to-vps)
- [Documentation](#documentation)

---

## Architecture

```
                    ┌─────────────────────────────────────────────┐
                    │                   VPS / Server               │
                    │                                             │
  Client ──────►   │  ┌─────────┐    ┌─────────┐                │
  (HTTP :80)       │  │  NGINX  │───►│ FastAPI  │                │
  (HTTPS :443)     │  │  Proxy  │    │  (API)   │                │
                    │  └─────────┘    └────┬─────┘                │
                    │                      │                      │
                    │            ┌─────────┴─────────┐           │
                    │            │                   │           │
                    │       ┌────▼─────┐      ┌─────▼────┐      │
                    │       │PostgreSQL│      │  Redis   │      │
                    │       │  (DB)    │      │ (Cache)  │      │
                    │       └──────────┘      └──────────┘      │
                    └─────────────────────────────────────────────┘

  GitHub Actions ──► Build ──► Push to Docker Hub ──► SSH Deploy ──► Health Verify
```

---

## Tech Stack

| Component | Technology | Version |
|-----------|-----------|---------|
| **API Framework** | FastAPI | 0.115+ |
| **ASGI Server** | Gunicorn + Uvicorn | Latest |
| **Database** | PostgreSQL | 16 |
| **Cache** | Redis | 7 |
| **Reverse Proxy** | NGINX | 1.27 |
| **Containerization** | Docker + Docker Compose | Latest |
| **CI/CD** | GitHub Actions | v4 |
| **Language** | Python | 3.12 |

---

## Project Structure

```
fastapi-production-deploy/
├── app/                          # Application source code
│   ├── main.py                   # FastAPI app factory & lifespan
│   ├── config.py                 # Environment configuration
│   ├── database.py               # Async SQLAlchemy setup
│   ├── redis_client.py           # Redis connection manager
│   ├── models.py                 # ORM models
│   ├── schemas.py                # Pydantic schemas
│   ├── routes/
│   │   ├── health.py             # Health check endpoints
│   │   └── items.py              # CRUD API endpoints
│   └── middleware/
│       └── logging_middleware.py  # Structured request logging
├── nginx/                        # NGINX configuration
│   ├── nginx.conf                # Main config
│   ├── conf.d/default.conf       # Server block
│   └── ssl/                      # SSL certificates
├── scripts/                      # Utility scripts
│   ├── backup.sh                 # Database backup
│   ├── restore.sh                # Database restore
│   └── healthcheck.sh            # Container health check
├── tests/                        # Test suite
│   ├── conftest.py               # Test fixtures
│   ├── test_health.py            # Health endpoint tests
│   └── test_items.py             # CRUD endpoint tests
├── docs/                         # Documentation
│   ├── DEPLOYMENT.md             # Deployment walkthrough
│   ├── SSL_SETUP.md              # SSL/TLS guide
│   ├── SECURITY.md               # Security hardening
│   ├── BACKUP_STRATEGY.md        # Backup & disaster recovery
│   └── MONITORING.md             # Monitoring setup
├── .github/workflows/
│   └── deploy.yml                # CI/CD pipeline
├── Dockerfile                    # Multi-stage Docker build
├── docker-compose.yml            # Production compose
├── docker-compose.override.yml   # Development overrides
├── .env.example                  # Environment template
├── requirements.txt              # Python dependencies
└── README.md                     # This file
```

---

## Quick Start (Windows)

### Prerequisites

- [Docker Desktop for Windows](https://docs.docker.com/desktop/install/windows-install/) (includes Docker Compose)
- [Git for Windows](https://git-scm.com/download/win)

### 1. Clone the Repository

```powershell
git clone https://github.com/YOUR_USERNAME/fastapi-production-deploy.git
cd fastapi-production-deploy
```

### 2. Configure Environment

```powershell
copy .env.example .env
# Edit .env with your preferred text editor and update values
```

### 3. Start All Services

```powershell
# Development mode (with hot-reload)
docker compose up -d --build

# Production mode (without dev overrides)
docker compose -f docker-compose.yml up -d --build
```

### 4. Verify

```powershell
# Check all containers are healthy
docker compose ps

# Test health endpoint
curl http://localhost/health

# Open API docs in browser
start http://localhost/docs
```

### 5. Create Your First Item

```powershell
curl -X POST http://localhost/api/v1/items `
  -H "Content-Type: application/json" `
  -d '{"title": "Hello World", "description": "My first item!"}'
```

### Stop Services

```powershell
docker compose down          # Stop containers
docker compose down -v       # Stop and remove volumes (deletes data!)
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | API info |
| `GET` | `/health` | Detailed health check (DB, Redis, uptime) |
| `GET` | `/health/live` | Liveness probe |
| `GET` | `/health/ready` | Readiness probe |
| `GET` | `/docs` | Swagger UI documentation |
| `GET` | `/api/v1/items` | List items (paginated) |
| `GET` | `/api/v1/items/{id}` | Get item by ID |
| `POST` | `/api/v1/items` | Create new item |
| `PUT` | `/api/v1/items/{id}` | Update item |
| `DELETE` | `/api/v1/items/{id}` | Delete item |

---

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `APP_NAME` | FastAPI Production App | Application name |
| `APP_VERSION` | 1.0.0 | Application version |
| `DEBUG` | false | Enable debug mode |
| `SECRET_KEY` | (change me) | Application secret key |
| `LOG_LEVEL` | INFO | Logging level |
| `POSTGRES_USER` | app_user | PostgreSQL username |
| `POSTGRES_PASSWORD` | app_password | PostgreSQL password |
| `POSTGRES_DB` | app_db | PostgreSQL database name |
| `POSTGRES_HOST` | db | PostgreSQL host |
| `POSTGRES_PORT` | 5432 | PostgreSQL port |
| `REDIS_HOST` | redis | Redis host |
| `REDIS_PORT` | 6379 | Redis port |

---

## Docker Services

| Service | Image | Internal Port | External Port | Health Check |
|---------|-------|--------------|---------------|-------------|
| **nginx** | nginx:1.27-alpine | 80, 443 | 80, 443 | HTTP check |
| **api** | Custom (Dockerfile) | 8000 | — (proxied) | `/health/live` |
| **db** | postgres:16-alpine | 5432 | — (internal) | `pg_isready` |
| **redis** | redis:7-alpine | 6379 | — (internal) | `redis-cli ping` |

All services include:
- ✅ Health checks
- ✅ Restart policy (`unless-stopped`)
- ✅ Resource limits (CPU + Memory)
- ✅ Named network isolation

---

## CI/CD Pipeline

The GitHub Actions pipeline (`.github/workflows/deploy.yml`) runs on push to `main`:

```
Push to main → Lint (Ruff) → Test (Pytest) → Build Image → Push to Docker Hub → Deploy via SSH → Verify Health
```

### Required GitHub Secrets

| Secret | Description |
|--------|-------------|
| `DOCKER_USERNAME` | Docker Hub username |
| `DOCKER_PASSWORD` | Docker Hub password or access token |
| `VPS_HOST` | Server IP address |
| `VPS_USER` | SSH username (e.g., `deploy`) |
| `VPS_SSH_KEY` | SSH private key for deployment |

---

## SSL Configuration

Three options documented in [docs/SSL_SETUP.md](docs/SSL_SETUP.md):

| Option | Domain Required? | Cost |
|--------|-----------------|------|
| Self-signed certificate | ❌ No | Free |
| Let's Encrypt (Certbot) | ✅ Yes | Free |
| Cloudflare SSL | ✅ Yes | Free |

---

## Security Measures

Detailed in [docs/SECURITY.md](docs/SECURITY.md):

- 🔒 SSH key-only authentication
- 🧱 UFW firewall (ports 22, 80, 443 only)
- 🚫 fail2ban intrusion prevention
- 🐳 Non-root Docker containers
- 🛡️ NGINX security headers (XSS, clickjacking, MIME sniffing)
- ⏱️ API rate limiting
- 🔑 Secrets management via `.env` (gitignored)

---

## Backup & Restore

Detailed in [docs/BACKUP_STRATEGY.md](docs/BACKUP_STRATEGY.md):

```powershell
# Manual backup (on server, in Git Bash or WSL)
bash scripts/backup.sh

# Restore from backup
bash scripts/restore.sh backups/backup_20240101_020000.sql.gz
```

- Daily automated backups at 2 AM via cron
- 7-day retention policy
- Compressed SQL dumps

---

## Monitoring

Detailed in [docs/MONITORING.md](docs/MONITORING.md):

```powershell
# Check container health
docker compose ps

# Real-time resource usage
docker stats

# Follow application logs
docker compose logs -f api
```

---

## Deployment to VPS

See the complete walkthrough: [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)

**Quick summary:**

1. Set up VPS (Ubuntu 22.04)
2. Install Docker & Docker Compose
3. Configure firewall (UFW)
4. Clone repository & configure `.env`
5. Run `docker compose -f docker-compose.yml up -d --build`
6. Set up automated backups
7. Configure GitHub Actions secrets

---

## Documentation

| Document | Description |
|----------|-------------|
| [DEPLOYMENT.md](docs/DEPLOYMENT.md) | Step-by-step deployment guide |
| [SSL_SETUP.md](docs/SSL_SETUP.md) | SSL/TLS certificate configuration |
| [SECURITY.md](docs/SECURITY.md) | Server security hardening |
| [BACKUP_STRATEGY.md](docs/BACKUP_STRATEGY.md) | Backup, restore & disaster recovery |
| [MONITORING.md](docs/MONITORING.md) | Monitoring & logging setup |

---

## License

This project is for educational purposes.
