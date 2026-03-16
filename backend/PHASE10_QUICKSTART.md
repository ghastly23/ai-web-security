# Phase 10: Quick Start Guide

## What is Phase 10?

Phase 10 adds **CI/CD Integration & Deployment** - complete containerization, automated pipelines, and production deployment infrastructure.

---

## Quick Deploy

### Option 1: Docker (Fastest)

```bash
cd backend

# Build image
docker build -t ai-security-reviewer .

# Run container
docker run -d -p 8080:8080 \
  -e ENVIRONMENT=production \
  ai-security-reviewer
```

### Option 2: Docker Compose (Recommended)

```bash
cd backend

# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f api
```

### Option 3: Kubernetes (Production)

```bash
# Deploy to cluster
kubectl apply -f deployment/kubernetes.yaml

# Check status
kubectl get pods -n ai-security-reviewer

# Access service
kubectl port-forward svc/ai-security-api 8080:80 -n ai-security-reviewer
```

---

## Files Created

```
backend/
├── Dockerfile                  # Container image
├── .dockerignore              # Build exclusions
├── docker-compose.yml         # Multi-container setup
├── .env.production            # Production config
├── .github/workflows/
│   └── ci-cd.yml             # CI/CD pipeline
└── deployment/
    ├── deploy.sh             # Deployment script
    ├── kubernetes.yaml       # K8s manifests
    └── nginx.conf            # Reverse proxy
```

---

## CI/CD Pipeline

### GitHub Actions Stages

1. **Lint** → Code quality (Black, Flake8)
2. **Test** → Unit tests + coverage
3. **Security** → Vulnerability scan
4. **Docker** → Build & test image
5. **Deploy** → Push to production

### Setup

1. Configure GitHub secrets:
   - `DOCKER_USERNAME`
   - `DOCKER_PASSWORD`
   - `DEPLOY_HOST`
   - `DEPLOY_USER`
   - `DEPLOY_KEY`

2. Push to main branch → Auto-deploy

---

## Key Features

| Feature | Description |
|---------|-------------|
| **Docker** | Containerized deployment |
| **Docker Compose** | Multi-service orchestration |
| **Kubernetes** | Production-grade orchestration |
| **CI/CD** | Automated testing & deployment |
| **Nginx** | Reverse proxy + rate limiting |
| **Auto-scaling** | 2-10 replicas based on load |
| **Health Checks** | Automated health monitoring |
| **Backups** | Automated backup system |

---

## Production Checklist

- [ ] Configure `.env.production`
- [ ] Set up GitHub secrets
- [ ] Configure domain & SSL
- [ ] Set up monitoring
- [ ] Configure backups
- [ ] Test health checks
- [ ] Load testing
- [ ] Security audit

---

## Quick Commands

```bash
# Build
docker build -t ai-security-reviewer .

# Run
docker-compose up -d

# Logs
docker-compose logs -f

# Stop
docker-compose down

# Deploy (production)
sudo bash deployment/deploy.sh

# Scale
docker-compose up -d --scale api=3

# Health check
curl http://localhost:8080/api/v1/health
```

---

## Deployment Options

### Local Development
```bash
docker-compose up -d
```

### Single Server
```bash
sudo bash deployment/deploy.sh
```

### Kubernetes Cluster
```bash
kubectl apply -f deployment/kubernetes.yaml
```

### Cloud Platforms
- AWS ECS/EKS
- Google Cloud Run/GKE
- Azure Container Instances/AKS
- DigitalOcean App Platform

---

## Monitoring

### Health Check
```bash
curl http://localhost:8080/api/v1/health
```

### Metrics
```bash
curl http://localhost:8080/api/v1/monitoring/metrics
```

### Logs
```bash
# Docker
docker-compose logs -f api

# Kubernetes
kubectl logs -f deployment/ai-security-api -n ai-security-reviewer
```

---

## Scaling

### Horizontal
```bash
# Docker Compose
docker-compose up -d --scale api=5

# Kubernetes
kubectl scale deployment ai-security-api --replicas=5 -n ai-security-reviewer
```

### Auto-scaling (K8s)
- Automatically scales 2-10 replicas
- Based on CPU (70%) and memory (80%)

---

## Security

✅ Non-root container user
✅ Minimal base image
✅ Rate limiting (Nginx)
✅ Health checks
✅ Resource limits
✅ Secret management
✅ SSL/TLS support

---

## Troubleshooting

### Container won't start
```bash
docker-compose logs api
docker ps -a
```

### Health check fails
```bash
curl -v http://localhost:8080/api/v1/health
docker-compose logs -f api
```

### High resource usage
```bash
docker stats
# Reduce WORKERS in .env
```

---

## Cost Estimates

### Cloud Hosting (Monthly)

| Provider | Instance | Cost |
|----------|----------|------|
| AWS | t3.medium | ~$50 |
| GCP | e2-medium | ~$45 |
| Azure | B2s | ~$40 |
| DigitalOcean | 2GB Droplet | ~$18 |

---

## Next Steps

1. **Local Testing**
   ```bash
   docker-compose up -d
   curl http://localhost:8080/api/v1/health
   ```

2. **CI/CD Setup**
   - Configure GitHub secrets
   - Push to trigger pipeline

3. **Production Deploy**
   ```bash
   sudo bash deployment/deploy.sh
   ```

4. **Monitoring**
   - Set up Prometheus/Grafana
   - Configure alerts

---

## Documentation

- **PHASE10_README.md** - Complete documentation
- **Dockerfile** - Container configuration
- **docker-compose.yml** - Service orchestration
- **kubernetes.yaml** - K8s deployment
- **ci-cd.yml** - GitHub Actions pipeline

---

**Phase 10 Complete! Production-ready deployment with full automation! 🚀**

## Summary

✅ **Containerization** - Docker + Docker Compose
✅ **Orchestration** - Kubernetes manifests
✅ **CI/CD** - GitHub Actions pipeline
✅ **Reverse Proxy** - Nginx configuration
✅ **Auto-scaling** - HPA configuration
✅ **Monitoring** - Health checks + metrics
✅ **Security** - Best practices implemented
✅ **Automation** - Deployment scripts

**The system is now production-ready and can be deployed to any cloud platform!**
