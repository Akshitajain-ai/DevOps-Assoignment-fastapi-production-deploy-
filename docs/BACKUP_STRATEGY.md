# Backup & Restart Strategy

---

## Backup Strategy

### Automated Database Backups

| Setting | Value |
|---------|-------|
| **Frequency** | Daily at 2:00 AM (server time) |
| **Retention** | Last 7 days |
| **Format** | Compressed SQL dump (`.sql.gz`) |
| **Storage** | `./backups/` directory on server |
| **Method** | `pg_dump` via Docker exec |

### Setup

```bash
# Make backup script executable
chmod +x scripts/backup.sh

# Test backup manually
./scripts/backup.sh

# Set up automated cron job
crontab -e
```

Add this line:

```cron
0 2 * * * cd /opt/fastapi-production-deploy && ./scripts/backup.sh >> /var/log/db-backup.log 2>&1
```

### Backup Verification

Periodically verify backups are valid:

```bash
# List backups
ls -lh backups/

# Test restore on a separate database (non-destructive)
docker exec -i postgres_db createdb -U app_user test_restore
gunzip -c backups/backup_LATEST.sql.gz | docker exec -i postgres_db psql -U app_user -d test_restore
docker exec -i postgres_db dropdb -U app_user test_restore
```

---

## Restore Procedure

### From Backup File

```bash
# Interactive restore (prompts for confirmation)
./scripts/restore.sh backups/backup_20240101_020000.sql.gz
```

### Manual Restore

```bash
# Stop API to prevent writes
docker compose stop api

# Restore from backup
gunzip -c backups/backup_YYYYMMDD_HHMMSS.sql.gz | \
  docker exec -i postgres_db psql -U app_user -d app_db --single-transaction

# Restart API
docker compose start api
```

---

## Restart Strategy

### Docker Restart Policies

All services are configured with `restart: unless-stopped`:

| Restart Policy | Behavior |
|---------------|----------|
| `no` | Never restart |
| `on-failure` | Restart only on non-zero exit code |
| `always` | Always restart (even on manual stop) |
| **`unless-stopped`** ✅ | Restart unless explicitly stopped with `docker compose stop` |

### System Boot Recovery

Docker containers with `unless-stopped` restart automatically after system reboot, provided the Docker daemon starts on boot:

```bash
# Ensure Docker starts on boot
sudo systemctl enable docker
```

### Manual Recovery Commands

```bash
# Restart a single service
docker compose restart api

# Restart all services
docker compose restart

# Force recreate containers
docker compose up -d --force-recreate

# Nuclear option: stop everything and start fresh
docker compose down
docker compose up -d --build
```

---

## Disaster Recovery Plan

### Scenario 1: Single Container Crash

**Recovery**: Automatic — Docker restart policy handles this.

```bash
# Verify container restarted
docker compose ps
docker compose logs api --tail=50
```

### Scenario 2: Database Corruption

**Recovery**:

1. Stop the API: `docker compose stop api`
2. Restore from backup: `./scripts/restore.sh backups/latest_backup.sql.gz`
3. Restart: `docker compose start api`

### Scenario 3: Full Server Failure

**Recovery**:

1. Provision new server
2. Install Docker
3. Clone repository
4. Copy `.env` file (from secure backup)
5. Copy latest database backup
6. Deploy: `docker compose up -d --build`
7. Restore database: `./scripts/restore.sh backup_file.sql.gz`
8. Update DNS/IP if needed

### Scenario 4: Docker Volume Loss

**Recovery**: Same as database corruption — restore from latest backup.

---

## Monitoring Backups

### Check Latest Backup

```bash
# View backup log
tail -20 /var/log/db-backup.log

# List backup files
ls -lht backups/ | head -5
```

### Alert on Failed Backups

Add to the end of your cron job:

```bash
0 2 * * * cd /opt/fastapi-production-deploy && ./scripts/backup.sh >> /var/log/db-backup.log 2>&1 || echo "Backup failed on $(date)" | mail -s "ALERT: DB Backup Failed" admin@example.com
```
