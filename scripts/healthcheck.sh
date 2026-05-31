#!/bin/bash
# =============================================
# Health Check Script (used by Docker HEALTHCHECK)
# =============================================

set -e

curl -f http://localhost:8000/health/live || exit 1
