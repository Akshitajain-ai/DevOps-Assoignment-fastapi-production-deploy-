#!/bin/bash
# =============================================
# PostgreSQL Restore Script
# =============================================
# Restores a database from a backup file
#
# Usage:
#   chmod +x scripts/restore.sh
#   ./scripts/restore.sh backups/backup_20240101_020000.sql.gz
# =============================================

set -euo pipefail

# Check arguments
if [ $# -eq 0 ]; then
    echo "Usage: $0 <backup_file.sql.gz>"
    echo ""
    echo "Available backups:"
    ls -lh backups/backup_*.sql.gz 2>/dev/null || echo "  No backups found"
    exit 1
fi

BACKUP_FILE="$1"
CONTAINER_NAME="postgres_db"

# Load environment variables
if [ -f .env ]; then
    export $(grep -v '^#' .env | xargs)
fi

DB_USER="${POSTGRES_USER:-app_user}"
DB_NAME="${POSTGRES_DB:-app_db}"

# Validate backup file
if [ ! -f "${BACKUP_FILE}" ]; then
    echo "[ERROR] Backup file not found: ${BACKUP_FILE}"
    exit 1
fi

echo "=========================================="
echo "PostgreSQL Restore — $(date)"
echo "=========================================="
echo "  File:     ${BACKUP_FILE}"
echo "  Database: ${DB_NAME}"
echo "  User:     ${DB_USER}"
echo "=========================================="

# Confirmation prompt
read -p "⚠️  This will OVERWRITE the current database. Continue? (yes/no): " CONFIRM
if [ "${CONFIRM}" != "yes" ]; then
    echo "Restore cancelled."
    exit 0
fi

# Stop the API to prevent connections
echo "[INFO] Stopping API service..."
docker compose stop api

# Restore
echo "[INFO] Restoring database from backup..."
gunzip -c "${BACKUP_FILE}" | docker exec -i "${CONTAINER_NAME}" psql \
    -U "${DB_USER}" \
    -d "${DB_NAME}" \
    --single-transaction

echo "[SUCCESS] Database restored from: ${BACKUP_FILE}"

# Restart the API
echo "[INFO] Restarting API service..."
docker compose start api

echo "=========================================="
echo "Restore complete!"
echo "=========================================="
