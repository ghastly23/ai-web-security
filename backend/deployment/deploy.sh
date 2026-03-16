#!/bin/bash

# AI Security Reviewer - Production Deployment Script

set -e

echo "=========================================="
echo "AI Security Reviewer - Deployment"
echo "=========================================="

# Configuration
APP_NAME="ai-security-reviewer"
DEPLOY_DIR="/opt/${APP_NAME}"
BACKUP_DIR="/opt/${APP_NAME}-backups"
DOCKER_IMAGE="${APP_NAME}:latest"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Functions
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
    log_error "Please run as root or with sudo"
    exit 1
fi

# Create directories
log_info "Creating directories..."
mkdir -p ${DEPLOY_DIR}
mkdir -p ${BACKUP_DIR}
mkdir -p ${DEPLOY_DIR}/data/{raw,processed,cache}
mkdir -p ${DEPLOY_DIR}/model_weights
mkdir -p ${DEPLOY_DIR}/logs

# Backup existing deployment
if [ -d "${DEPLOY_DIR}/backend" ]; then
    log_info "Backing up existing deployment..."
    BACKUP_NAME="${APP_NAME}-$(date +%Y%m%d-%H%M%S).tar.gz"
    tar -czf "${BACKUP_DIR}/${BACKUP_NAME}" -C ${DEPLOY_DIR} . 2>/dev/null || true
    log_info "Backup created: ${BACKUP_NAME}"
fi

# Pull latest code
log_info "Pulling latest code..."
cd ${DEPLOY_DIR}
if [ -d ".git" ]; then
    git pull origin main
else
    log_warn "Not a git repository. Skipping pull."
fi

# Build Docker image
log_info "Building Docker image..."
cd ${DEPLOY_DIR}/backend
docker build -t ${DOCKER_IMAGE} .

# Stop existing containers
log_info "Stopping existing containers..."
docker-compose down || true

# Start new containers
log_info "Starting new containers..."
docker-compose up -d

# Wait for health check
log_info "Waiting for application to be healthy..."
sleep 10

# Check health
HEALTH_CHECK=$(curl -s http://localhost:8080/api/v1/health | grep -o '"status":"healthy"' || echo "")
if [ -n "$HEALTH_CHECK" ]; then
    log_info "✓ Application is healthy"
else
    log_error "✗ Application health check failed"
    log_warn "Rolling back..."
    docker-compose down
    exit 1
fi

# Show running containers
log_info "Running containers:"
docker-compose ps

# Cleanup old images
log_info "Cleaning up old Docker images..."
docker image prune -f

# Cleanup old backups (keep last 5)
log_info "Cleaning up old backups..."
cd ${BACKUP_DIR}
ls -t | tail -n +6 | xargs -r rm --

echo ""
log_info "=========================================="
log_info "Deployment completed successfully!"
log_info "=========================================="
log_info "API: http://localhost:8080"
log_info "Docs: http://localhost:8080/api/docs"
log_info "Health: http://localhost:8080/api/v1/health"
echo ""
