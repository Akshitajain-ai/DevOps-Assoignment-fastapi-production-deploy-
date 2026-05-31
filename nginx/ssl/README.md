# SSL Certificate Directory

This directory is where SSL certificates should be placed for NGINX HTTPS configuration.

## Required Files

| File | Description |
|------|-------------|
| `fullchain.pem` | SSL certificate + intermediate certificates |
| `privkey.pem` | Private key |

## Setup Options

See [SSL_SETUP.md](../../docs/SSL_SETUP.md) for detailed instructions on:
- **Option A**: Let's Encrypt (free, requires domain)
- **Option B**: Self-signed certificates (no domain needed)
- **Option C**: Cloudflare SSL (requires Cloudflare account)

## ⚠️ Security

- **NEVER** commit SSL certificates to Git
- These files are excluded via `.gitignore`
- Store production certificates securely on the server
