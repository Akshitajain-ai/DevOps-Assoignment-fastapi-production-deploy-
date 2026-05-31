# Server Security Guide

Comprehensive security hardening measures for the production deployment.

---

## 1. SSH Hardening

### Disable Password Authentication (Use SSH Keys Only)

```bash
# Generate SSH key pair (on your LOCAL Windows machine, in PowerShell)
ssh-keygen -t ed25519 -C "your-email@example.com"

# Copy public key to server
type $env:USERPROFILE\.ssh\id_ed25519.pub | ssh deploy@your-server-ip "mkdir -p ~/.ssh && cat >> ~/.ssh/authorized_keys"

# On the SERVER, disable password login
sudo nano /etc/ssh/sshd_config
```

Update these values:

```
PasswordAuthentication no
PubkeyAuthentication yes
PermitRootLogin no
MaxAuthTries 3
```

```bash
# Restart SSH
sudo systemctl restart sshd
```

> ⚠️ **WARNING**: Test SSH key login in a NEW terminal before closing your current session!

---

## 2. Firewall (UFW)

```bash
# Reset and configure
sudo ufw default deny incoming
sudo ufw default allow outgoing

# Allow only necessary ports
sudo ufw allow 22/tcp     # SSH
sudo ufw allow 80/tcp     # HTTP
sudo ufw allow 443/tcp    # HTTPS

# Enable
sudo ufw enable
sudo ufw status verbose
```

### Block Specific IPs (if needed)

```bash
sudo ufw deny from 192.168.1.100
```

---

## 3. fail2ban Setup

### Install fail2ban

```bash
sudo apt install -y fail2ban
```

### Configure fail2ban

```bash
sudo nano /etc/fail2ban/jail.local
```

Add the following configuration:

```ini
[DEFAULT]
bantime  = 3600       # Ban for 1 hour
findtime = 600        # Within 10 minutes
maxretry = 5          # After 5 failed attempts
action   = %(action_mwl)s

[sshd]
enabled  = true
port     = ssh
filter   = sshd
logpath  = /var/log/auth.log
maxretry = 3
bantime  = 86400      # Ban for 24 hours for SSH

[nginx-http-auth]
enabled  = true
filter   = nginx-http-auth
logpath  = /var/log/nginx/error.log
maxretry = 5

[nginx-limit-req]
enabled  = true
filter   = nginx-limit-req
logpath  = /var/log/nginx/error.log
maxretry = 10
findtime = 120
bantime  = 600
```

```bash
# Start and enable
sudo systemctl enable fail2ban
sudo systemctl start fail2ban

# Check status
sudo fail2ban-client status
sudo fail2ban-client status sshd
```

---

## 4. Docker Security Best Practices

### Implemented in This Project

| Practice | Implementation |
|----------|---------------|
| **Non-root user** | Dockerfile creates and uses `appuser` |
| **Multi-stage build** | Only runtime dependencies in final image |
| **Minimal base image** | Uses `python:3.12-slim` |
| **No privileged mode** | Containers run without `--privileged` |
| **Resource limits** | CPU and memory limits in docker-compose.yml |
| **Health checks** | All containers have health checks |
| **Network isolation** | Services on internal `app-network` |
| **Exposed ports minimized** | Only NGINX exposes ports 80/443 |

### Additional Docker Hardening

```bash
# Prevent containers from gaining new privileges
# Add to docker-compose.yml service definition:
security_opt:
  - no-new-privileges:true

# Read-only root filesystem (where possible)
read_only: true
tmpfs:
  - /tmp
```

---

## 5. NGINX Security Headers

Already configured in `nginx/conf.d/default.conf`:

| Header | Value | Purpose |
|--------|-------|---------|
| `X-Frame-Options` | `SAMEORIGIN` | Prevents clickjacking |
| `X-Content-Type-Options` | `nosniff` | Prevents MIME sniffing |
| `X-XSS-Protection` | `1; mode=block` | XSS filter |
| `Referrer-Policy` | `strict-origin-when-cross-origin` | Controls referrer info |
| `Content-Security-Policy` | `default-src 'self'` | Prevents injection |
| `server_tokens` | `off` | Hides NGINX version |

---

## 6. Rate Limiting

Configured in NGINX:

```nginx
# API endpoints: 10 requests/second with burst of 20
limit_req zone=api_limit burst=20 nodelay;

# Login endpoints: 5 requests/minute
limit_req zone=login_limit burst=5 nodelay;
```

---

## 7. Secrets Management

### Do's

- ✅ Use `.env` files (excluded from Git via `.gitignore`)
- ✅ Use GitHub Actions Secrets for CI/CD
- ✅ Generate strong, random passwords
- ✅ Rotate secrets periodically

### Don'ts

- ❌ Never commit `.env` to Git
- ❌ Never hardcode secrets in source code
- ❌ Never use default passwords in production
- ❌ Never share secrets in plain text

### Generate Strong Secrets

```powershell
# PowerShell (Windows)
-join ((48..57) + (65..90) + (97..122) | Get-Random -Count 64 | ForEach-Object {[char]$_})
```

```bash
# Bash (Linux/macOS)
openssl rand -base64 48
```

---

## 8. Automatic Security Updates

```bash
# Install unattended-upgrades
sudo apt install -y unattended-upgrades

# Enable automatic security updates
sudo dpkg-reconfigure --priority=low unattended-upgrades
```
