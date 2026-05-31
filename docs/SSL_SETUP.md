# SSL/TLS Setup Guide

This document covers three approaches for configuring SSL/TLS certificates.

---

## Option A: Self-Signed Certificate (No Domain Required)

Best for: **Development, testing, and assignments without a domain name.**

### Generate Self-Signed Certificate

```bash
# Create SSL directory
mkdir -p nginx/ssl

# Generate self-signed certificate (valid for 365 days)
openssl req -x509 -nodes -days 365 \
  -newkey rsa:2048 \
  -keyout nginx/ssl/privkey.pem \
  -out nginx/ssl/fullchain.pem \
  -subj "/C=IN/ST=State/L=City/O=Development/CN=localhost"
```

### Enable SSL in NGINX

Edit `nginx/conf.d/default.conf`:

1. Uncomment the HTTPS server block (port 443)
2. Update `server_name` to `localhost`
3. The HTTP to HTTPS redirect is optional for self-signed certs

### Verify

```bash
# Restart NGINX
docker compose restart nginx

# Test (use -k to skip certificate verification)
curl -k https://localhost/health
```

> ⚠️ **Note**: Browsers will show a security warning for self-signed certificates. This is expected — click "Advanced" → "Proceed" to continue.

---

## Option B: Let's Encrypt with Certbot (Requires Domain)

Best for: **Production deployments with a real domain name.**

### Prerequisites

- A registered domain name pointing to your server IP (A record)
- Port 80 accessible from the internet

### Install Certbot

```bash
sudo apt install -y certbot
```

### Obtain Certificate

```bash
# Stop NGINX temporarily
docker compose stop nginx

# Get certificate
sudo certbot certonly --standalone \
  -d your-domain.com \
  --non-interactive \
  --agree-tos \
  --email your-email@example.com

# Copy certificates to project
sudo cp /etc/letsencrypt/live/your-domain.com/fullchain.pem nginx/ssl/
sudo cp /etc/letsencrypt/live/your-domain.com/privkey.pem nginx/ssl/
sudo chown $USER:$USER nginx/ssl/*.pem
```

### Enable SSL in NGINX

Edit `nginx/conf.d/default.conf`:

1. Uncomment the HTTPS server block
2. Replace `your-domain.com` with your actual domain
3. Uncomment the HTTP → HTTPS redirect block

### Auto-Renewal

```bash
# Test renewal
sudo certbot renew --dry-run

# Add to crontab (auto-renew every 60 days)
crontab -e
# Add:
# 0 3 1 */2 * sudo certbot renew --quiet && cd /opt/fastapi-production-deploy && docker compose restart nginx
```

---

## Option C: Cloudflare SSL (Bonus)

Best for: **Production with Cloudflare DNS and CDN.**

### Setup Steps

1. **Add domain to Cloudflare** (free plan)
2. **Update DNS nameservers** at your domain registrar
3. **Set SSL/TLS mode** to "Full (Strict)" in Cloudflare dashboard
4. **Generate Origin Certificate**:
   - Go to SSL/TLS → Origin Server → Create Certificate
   - Save certificate as `nginx/ssl/fullchain.pem`
   - Save private key as `nginx/ssl/privkey.pem`
5. **Enable NGINX SSL** (same as Option B)

### Benefits

- Free SSL certificates (15-year validity)
- DDoS protection
- CDN caching
- Web Application Firewall (WAF)
- Rate limiting

---

## Verify SSL Configuration

```bash
# Check certificate details
openssl s_client -connect localhost:443 -servername localhost < /dev/null 2>/dev/null | openssl x509 -noout -text

# Test HTTPS endpoint
curl -k https://localhost/health
```
