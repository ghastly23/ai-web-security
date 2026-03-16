# AI Security Reviewer - Backend

Production-ready AI-powered security vulnerability detection system for GitHub commits.

## Phase 1: Project Initialization & Backend Structure

This phase establishes the foundational backend infrastructure with FastAPI.

---

## Features (Phase 1)

- ✅ FastAPI server with structured architecture
- ✅ Environment-based configuration management
- ✅ Structured JSON logging
- ✅ Health check and status endpoints
- ✅ CORS middleware
- ✅ Clean architecture separation

---

## Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes/
│   │       ├── __init__.py
│   │       └── health.py          # Health check endpoints
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py              # Configuration management
│   │   └── logging.py             # Structured logging
│   └── models/
│       └── __init__.py
├── main.py                         # Application entry point
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment variables template
└── README.md                       # This file
```

---

## Setup Instructions

### 1. Prerequisites

- Python 3.11 or higher
- pip package manager
- Virtual environment tool (venv)

### 2. Create Virtual Environment

```bash
# Navigate to backend directory
cd ai-security-reviewer/backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate

# On Linux/Mac:
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure Environment

```bash
# Copy example environment file
copy .env.example .env

# Edit .env file with your configuration
# For Phase 1, default values are sufficient
```

### 5. Run the Application

```bash
# Run with Python
python main.py

# Or run with Uvicorn directly
uvicorn main:app --host 0.0.0.0 --port 8080 --reload
```

---

## API Endpoints

### Health Check

**GET** `/api/v1/health`

Returns basic health status.

**Response:**
```json
{
  "status": "healthy",
  "app_name": "AI Security Reviewer",
  "version": "1.0.0",
  "environment": "development",
  "timestamp": "2024-01-01T12:00:00.000000"
}
```

### Status Check

**GET** `/api/v1/health/status`

Returns detailed status with service information.

**Response:**
```json
{
  "status": "operational",
  "app_name": "AI Security Reviewer",
  "version": "1.0.0",
  "environment": "development",
  "timestamp": "2024-01-01T12:00:00.000000",
  "services": {
    "api": "operational",
    "database": "not_configured",
    "ml_model": "not_loaded",
    "github_integration": "not_configured"
  }
}
```

### Root Endpoint

**GET** `/`

Returns welcome message and API information.

### API Documentation

- **Swagger UI**: http://localhost:8080/api/docs
- **ReDoc**: http://localhost:8080/api/redoc

---

## Testing the Server

### Using cURL

```bash
# Health check
curl http://localhost:8080/api/v1/health

# Status check
curl http://localhost:8080/api/v1/health/status

# Root endpoint
curl http://localhost:8080/
```

### Using Browser

Navigate to:
- http://localhost:8080/
- http://localhost:8080/api/docs
- http://localhost:8080/api/v1/health

---

## Configuration

All configuration is managed through environment variables in `.env` file:

| Variable | Description | Default |
|----------|-------------|---------|
| APP_NAME | Application name | AI Security Reviewer |
| APP_VERSION | Application version | 1.0.0 |
| ENVIRONMENT | Environment (development/production) | development |
| DEBUG | Enable debug mode | True |
| HOST | Server host | 0.0.0.0 |
| PORT | Server port | 8080 |
| LOG_LEVEL | Logging level | INFO |

---

## Logging

The application uses structured logging:

- **Development**: Human-readable format
- **Production**: JSON format for log aggregation

Log levels: INFO, WARNING, ERROR

---

## Architecture Principles

This project follows:

- **Clean Architecture**: Separation of concerns
- **SOLID Principles**: Maintainable and extensible code
- **Type Safety**: Full type hints with Pydantic
- **Security First**: No hardcoded secrets, input validation
- **Production Ready**: Proper error handling and logging

---

## Next Phases

- Phase 2: Dataset ingestion and preprocessing
- Phase 3: Model training pipeline
- Phase 4: Vulnerability detection service
- Phase 5: Code parsing with Tree-sitter
- Phase 6: GitHub webhook integration
- Phase 7: Security explanation engine
- Phase 8: Fix suggestion engine
- Phase 9: Frontend dashboard
- Phase 10: Deployment and production hardening

---

## Troubleshooting

### Port Already in Use

```bash
# Change PORT in .env file
PORT=8081
```

### Module Not Found

```bash
# Ensure virtual environment is activated
# Reinstall dependencies
pip install -r requirements.txt
```

### Import Errors

```bash
# Run from backend directory
cd backend
python main.py
```

---

## Development Guidelines

- Follow PEP8 style guide
- Use type hints for all functions
- Add docstrings to all modules and functions
- Use structured logging (no print statements)
- Validate all external inputs
- Never hardcode secrets

---

## License

Proprietary - AI Security Reviewer

---

## Support

For issues or questions, refer to project documentation.
