# Deployment Walkthrough

Complete step-by-step guide to deploying the FastAPI Production App on a VPS.

---

## Prerequisites

| Requirement | Version |
|-------------|---------|
| Ubuntu Server | 22.04 LTS |
| Docker | 24.0+ |
| Docker Compose | v2.20+ |
| Git | 2.30+ |

---

## Step 1: Server Initial Setup

### 1.1 Connect to Your VPS

```bash
ssh root@your-server-ip
```

### 1.2 Create a Deploy User (Don't Run as Root)

```bash
# Create user
adduser deploy
usermod -aG sudo deploy
usermod -aG docker deploy

# Switch to deploy user
su - deploy
```

### 1.3 Update System Packages

```bash
sudo apt update && sudo apt upgrade -y
```

---

## Step 2: Install Docker & Docker Compose

```bash
# Install Docker
curl -fsSL https://get.docker.com | sudo sh

# Add user to docker group
sudo usermod -aG docker $USER

# Verify installation
docker --version
docker compose version
```

> **Note**: Log out and back in for group changes to take effect.

---

## Step 3: Configure Firewall (UFW)

```bash
# Enable UFW
sudo ufw default deny incoming
sudo ufw default allow outgoing

# Allow essential ports
sudo ufw allow 22/tcp      # SSH
sudo ufw allow 80/tcp      # HTTP
sudo ufw allow 443/tcp     # HTTPS

# Enable firewall
sudo ufw enable
sudo ufw status
```

---

## Step 4: Clone & Configure the Project

### 4.1 Clone the Repository

```bash
cd /opt
sudo mkdir fastapi-production-deploy
sudo chown deploy:deploy fastapi-production-deploy
git clone https://github.com/YOUR_USERNAME/fastapi-production-deploy.git
cd fastapi-production-deploy
```

### 4.2 Configure Environment Variables

```bash
cp .env.example .env
nano .env
```

**Critical variables to update:**

```env
SECRET_KEY=<generate-a-64-char-random-string>
POSTGRES_PASSWORD=<strong-random-password>
DEBUG=false
```

Generate a secret key:

```bash
python3 -c "import secrets; print(secrets.token_urlsafe(64))"
```

---

## Step 5: Deploy

### 5.1 Build and Start All Services

```bash
# Production deployment (without dev overrides)
docker compose -f docker-compose.yml up -d --build
```

### 5.2 Verify All Containers Are Running

```bash
docker compose ps
```

Expected output:

```
NAME            STATUS                    PORTS
fastapi_app     Up (healthy)              8000/tcp
nginx_proxy     Up (healthy)              0.0.0.0:80->80/tcp, 0.0.0.0:443->443/tcp
postgres_db     Up (healthy)              5432/tcp
redis_cache     Up (healthy)              6379/tcp
```

### 5.3 Test the Deployment

```bash
# Health check
curl http://localhost/health

# API test
curl -X POST http://localhost/api/v1/items \
  -H "Content-Type: application/json" \
  -d '{"title": "Hello World", "description": "First item!"}'

# List items
curl http://localhost/api/v1/items
```

---

## Step 6: Set Up Automated Backups

```bash
# Make script executable
chmod +x scripts/backup.sh

# Test backup
./scripts/backup.sh

# Add to crontab (daily at 2 AM)
crontab -e
# Add this line:
# 0 2 * * * cd /opt/fastapi-production-deploy && ./scripts/backup.sh >> /var/log/db-backup.log 2>&1
```

---

## Step 7: Set Up GitHub Actions Secrets

In your GitHub repository, go to **Settings → Secrets and variables → Actions** and add:

| Secret | Value |
|--------|-------|
| `DOCKER_USERNAME` | Your Docker Hub username |
| `DOCKER_PASSWORD` | Your Docker Hub password/token |
| `VPS_HOST` | Your server IP address |
| `VPS_USER` | `deploy` |
| `VPS_SSH_KEY` | Contents of your SSH private key |

---

## Useful Commands

| Command | Description |
|---------|-------------|
| `docker compose ps` | Check container status |
| `docker compose logs -f api` | Follow API logs |
| `docker compose logs -f nginx` | Follow NGINX logs |
| `docker compose restart api` | Restart API service |
| `docker compose down` | Stop all services |
| `docker compose up -d --build` | Rebuild and restart |
| `docker system prune -f` | Clean unused images/containers |

---

## Troubleshooting

### Container won't start?

```bash
# Check logs
docker compose logs api
docker compose logs db

# Check if port is in use
sudo lsof -i :80
sudo lsof -i :5432
```

### Database connection failed?

```bash
# Verify DB is healthy
docker exec postgres_db pg_isready -U app_user

# Check DB logs
docker compose logs db
```

### NGINX 502 Bad Gateway?

```bash
# Check if API container is running
docker compose ps api

# Check NGINX config
docker exec nginx_proxy nginx -t
```
