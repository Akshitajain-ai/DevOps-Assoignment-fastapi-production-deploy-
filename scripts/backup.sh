#!/bin/bash
# =============================================
# PostgreSQL Backup Script
# =============================================
# Creates a compressed backup of the PostgreSQL database
# Retains the last 7 daily backups
#
# Usage:
#   chmod +x scripts/backup.sh
#   ./scripts/backup.sh
#
# Cron setup (daily at 2 AM):
#   0 2 * * * /path/to/project/scripts/backup.sh >> /var/log/db-backup.log 2>&1
# =============================================

set -euo pipefail

# Configuration
BACKUP_DIR="./backups"
CONTAINER_NAME="postgres_db"
RETENTION_DAYS=7
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_FILE="${BACKUP_DIR}/backup_${TIMESTAMP}.sql.gz"

# Load environment variables
if [ -f .env ]; then
    export $(grep -v '^#' .env | xargs)
fi

DB_USER="${POSTGRES_USER:-app_user}"
DB_NAME="${POSTGRES_DB:-app_db}"

echo "=========================================="
echo "PostgreSQL Backup — $(date)"
echo "=========================================="

# Create backup directory
mkdir -p "${BACKUP_DIR}"

# Perform backup
echo "[INFO] Starting backup of database '${DB_NAME}'..."
docker exec "${CONTAINER_NAME}" pg_dump \
    -U "${DB_USER}" \
    -d "${DB_NAME}" \
    --format=plain \
    --no-owner \
    --no-privileges \
    | gzip > "${BACKUP_FILE}"

# Verify backup
if [ -f "${BACKUP_FILE}" ] && [ -s "${BACKUP_FILE}" ]; then
    FILESIZE=$(du -h "${BACKUP_FILE}" | cut -f1)
    echo "[SUCCESS] Backup created: ${BACKUP_FILE} (${FILESIZE})"
else
    echo "[ERROR] Backup file is empty or missing!"
    exit 1
fi

# Clean up old backups (retain last N days)
echo "[INFO] Cleaning backups older than ${RETENTION_DAYS} days..."
find "${BACKUP_DIR}" -name "backup_*.sql.gz" -mtime +${RETENTION_DAYS} -delete

# List remaining backups
echo "[INFO] Current backups:"
ls -lh "${BACKUP_DIR}"/backup_*.sql.gz 2>/dev/null || echo "  No backups found"

echo "=========================================="
echo "Backup complete!"
echo "=========================================="
