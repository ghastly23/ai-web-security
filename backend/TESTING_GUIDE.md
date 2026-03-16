# Quick Testing Guide

## Prerequisites
✅ Virtual environment activated: `venv\Scripts\activate`
✅ Dependencies installed: `pip install -r requirements.txt`

## Test the System (3 Ways)

### Option 1: Start the Server (Recommended)

```bash
# Start the server
python main.py

# Server should start on http://localhost:8080
# You'll see: "Uvicorn running on http://127.0.0.1:8080"
```

**Then test via:**

1. **Browser - Swagger UI**: http://localhost:8080/api/docs
   - Interactive API documentation
   - Test all endpoints directly

2. **Browser - Dashboard**: Open `dashboard.html` in browser
   - Test fix generation with live code
   - See statistics and metrics

3. **API Calls**:
```bash
# Health check
curl http://localhost:8080/api/health

# Test fix generation
curl -X POST "http://localhost:8080/api/fixer/generate" \
  -H "Content-Type: application/json" \
  -d "{\"code\":\"SELECT * FROM users WHERE id = '\" + userId + \"'\",\"vulnerability_type\":\"sql_injection\",\"language\":\"python\"}"

# Get monitoring metrics
curl http://localhost:8080/api/monitoring/metrics
```

---

### Option 2: Run Existing Test Scripts

```bash
# Test Phase 5 - Code Parsing
python test_phase5.py

# Test Phase 6 - GitHub Integration
python test_phase6.py

# Test Phase 7 - Security Explanations
python test_phase7.py

# Test Phase 8 - Fix Generation (RECOMMENDED)
python test_phase8.py

# Test Phase 9 - Monitoring
python test_phase9.py
```

---

### Option 3: Run Demo Scripts

```bash
# Demo fix generation (standalone)
python demo_phase8_standalone.py

# Demo fix generation (with API)
python demo_phase8.py

# Demo monitoring
python demo_phase9.py
```

---

## What Works WITHOUT Training

✅ **Fix Generation** - Pattern-based fixes for 20+ vulnerability types
✅ **Code Parsing** - AST analysis for Python, JavaScript, Java, etc.
✅ **GitHub Integration** - Webhook handling, PR comments
✅ **Security Explanations** - CWE mapping, severity assessment, attack scenarios
✅ **Monitoring** - Metrics collection, analytics, dashboards
✅ **Basic Detection** - Rule-based vulnerability detection

## What Needs Training

❌ **ML-based Detection** - Requires trained model in `model_weights/`
   - System falls back to AST-only analysis if model not found
   - You'll see: "WARNING - Model not found, using AST-only analysis"

---

## Quick Test Checklist

1. ✅ **Server starts**: `python main.py` → No errors, shows "Uvicorn running"
2. ✅ **Health check**: Visit http://localhost:8080/api/health → Returns JSON
3. ✅ **Swagger UI**: Visit http://localhost:8080/api/docs → Shows API docs
4. ✅ **Fix generation**: Run `python test_phase8.py` → Generates fixes
5. ✅ **Dashboard**: Open `dashboard.html` → UI loads and works

---

## Common Issues

**Issue**: Import errors when starting server
**Fix**: Clear cache: `del /s /q __pycache__` then restart

**Issue**: Pydantic warnings about "model_" namespace
**Fix**: These are harmless warnings, system works fine

**Issue**: "Model not found" warning
**Fix**: Expected - system uses AST-only detection (still works!)

**Issue**: Performance monitoring unavailable
**Fix**: Install psutil: `pip install psutil==5.9.8`

---

## Next Steps After Testing

1. **Configure GitHub** (optional):
   - Add `GITHUB_TOKEN` to `.env`
   - Set up webhook for PR scanning

2. **Train Model** (optional):
   - Get vulnerability dataset (BigVul, Devign)
   - Run training via API or script

3. **Deploy** (optional):
   - Docker: `docker-compose up -d`
   - Kubernetes: `kubectl apply -f deployment/kubernetes.yaml`

---

## Need Help?

- Check logs for errors
- Review phase documentation (PHASE8_README.md, etc.)
- Test individual components with test scripts
