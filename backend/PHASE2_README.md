# Phase 2: Dataset Ingestion & Preprocessing

## Overview

Phase 2 implements a complete dataset management system with support for vulnerability datasets (BigVul and Devign), data validation, cleaning, and preprocessing pipelines.

---

## Features Added

- ✅ Dataset loader infrastructure with abstract base class
- ✅ BigVul dataset loader (JSON, JSONL, CSV formats)
- ✅ Devign dataset loader (JSON format)
- ✅ Data validation and sanitization
- ✅ Code cleaning and normalization
- ✅ Dataset statistics and analysis
- ✅ Streaming support for large datasets
- ✅ REST API endpoints for dataset management
- ✅ Sample datasets for testing

---

## Architecture

```
app/
├── dataset/
│   ├── __init__.py
│   ├── models.py              # Data models (CodeSample, DatasetInfo, etc.)
│   ├── service.py             # Dataset service orchestration
│   ├── loaders/
│   │   ├── __init__.py
│   │   ├── base.py            # Abstract base loader
│   │   ├── bigvul.py          # BigVul dataset loader
│   │   └── devign.py          # Devign dataset loader
│   └── preprocessing/
│       ├── __init__.py
│       ├── validator.py       # Data validation
│       └── cleaner.py         # Data cleaning
└── api/
    └── routes/
        └── dataset.py         # Dataset API endpoints

data/
├── raw/                       # Raw dataset files
│   ├── bigvul.json
│   └── devign.json
├── processed/                 # Processed datasets
└── cache/                     # Cached data
```

---

## Data Models

### CodeSample

Represents a single code sample with vulnerability information:

```python
{
    "id": "unique_id",
    "code": "source code",
    "language": "c",
    "is_vulnerable": true,
    "vulnerability_type": "buffer_overflow",
    "severity": "high",
    "cwe_id": "CWE-120",
    "description": "Buffer overflow vulnerability",
    "metadata": {}
}
```

### Supported Vulnerability Types

- SQL Injection
- Command Injection
- Path Traversal
- Buffer Overflow
- XSS
- Insecure Deserialization
- Hardcoded Secrets
- Memory Leak
- Null Pointer
- Race Condition

### Severity Levels

- Critical
- High
- Medium
- Low
- Info

---

## Dataset Loaders

### BigVul Loader

Supports multiple formats:
- JSON (single file with array)
- JSONL (line-delimited JSON)
- CSV (comma-separated values)

Features:
- Automatic format detection
- CWE to vulnerability type mapping
- Language detection (C/C++)
- Streaming support for large files

### Devign Loader

Supports JSON format with:
- Vulnerability type inference from code patterns
- Project metadata extraction
- C language focus

---

## Data Preprocessing

### Validation

- Minimum code length: 10 characters
- Maximum code length: 50,000 characters
- Code structure validation
- Suspicious pattern detection

### Cleaning

- Whitespace normalization
- Comment removal (language-aware)
- String literal normalization
- Duplicate removal
- Code truncation

---

## API Endpoints

### List Datasets

**GET** `/api/v1/datasets`

Returns list of available datasets.

**Response:**
```json
{
  "datasets": ["bigvul", "devign"],
  "total": 2
}
```

### Get Dataset Info

**GET** `/api/v1/datasets/{dataset_name}/info`

Returns dataset metadata and statistics.

**Response:**
```json
{
  "name": "BigVul",
  "version": "1.0",
  "total_samples": 5,
  "vulnerable_samples": 3,
  "safe_samples": 2,
  "languages": ["c"],
  "vulnerability_types": {
    "buffer_overflow": 1,
    "command_injection": 1,
    "memory_leak": 1
  },
  "created_at": "2024-01-01T12:00:00",
  "source": "BigVul Dataset"
}
```

### Get Dataset Samples

**GET** `/api/v1/datasets/{dataset_name}/samples?limit=10&offset=0`

Returns code samples from dataset.

**Parameters:**
- `limit`: Number of samples (1-100, default: 10)
- `offset`: Skip samples (default: 0)

**Response:**
```json
[
  {
    "id": "bigvul_001",
    "code": "void copy_data(char *dest, char *src) {...",
    "language": "c",
    "is_vulnerable": true,
    "vulnerability_type": "buffer_overflow",
    "severity": "high"
  }
]
```

### Get Dataset Statistics

**GET** `/api/v1/datasets/{dataset_name}/stats?sample_size=1000`

Returns detailed statistics.

**Parameters:**
- `sample_size`: Number of samples to analyze (100-10000, default: 1000)

**Response:**
```json
{
  "total_samples": 5,
  "vulnerable_count": 3,
  "safe_count": 2,
  "language_distribution": {"c": 5},
  "vulnerability_distribution": {
    "buffer_overflow": 1,
    "command_injection": 1,
    "memory_leak": 1
  },
  "severity_distribution": {
    "critical": 1,
    "high": 1,
    "medium": 1
  },
  "avg_code_length": 150.5,
  "min_code_length": 45,
  "max_code_length": 250
}
```

---

## Usage Examples

### Loading a Dataset

```python
from pathlib import Path
from app.dataset import DatasetService

# Initialize service
service = DatasetService(
    data_dir=Path("data/raw"),
    cache_dir=Path("data/cache")
)

# Load BigVul dataset
loader = service.load_dataset("bigvul")

# Iterate through samples
for sample in loader.load():
    print(f"ID: {sample.id}")
    print(f"Vulnerable: {sample.is_vulnerable}")
    print(f"Code: {sample.code[:100]}...")
```

### Preprocessing Samples

```python
from app.dataset import DatasetService

service = DatasetService(
    data_dir=Path("data/raw"),
    cache_dir=Path("data/cache")
)

# Load samples
loader = service.load_dataset("bigvul")
samples = list(loader.load())

# Preprocess
processed = service.preprocess_samples(
    samples,
    clean=True,
    validate=True
)

print(f"Processed {len(processed)} samples")
```

### Calculate Statistics

```python
from app.dataset import DatasetService

service = DatasetService(
    data_dir=Path("data/raw"),
    cache_dir=Path("data/cache")
)

loader = service.load_dataset("bigvul")
samples = list(loader.load())

stats = service.calculate_statistics(samples)
print(f"Total: {stats.total_samples}")
print(f"Vulnerable: {stats.vulnerable_count}")
print(f"Languages: {stats.language_distribution}")
```

---

## Testing the API

### Start the Server

```bash
cd backend
venv\Scripts\activate
python main.py
```

### Test Endpoints

```bash
# List datasets
curl http://localhost:8080/api/v1/datasets

# Get BigVul info
curl http://localhost:8080/api/v1/datasets/bigvul/info

# Get samples
curl "http://localhost:8080/api/v1/datasets/bigvul/samples?limit=5"

# Get statistics
curl "http://localhost:8080/api/v1/datasets/bigvul/stats?sample_size=100"
```

### Using Browser

Navigate to:
- http://localhost:8080/api/docs
- Try the dataset endpoints interactively

---

## Adding Custom Datasets

### 1. Place Dataset File

```bash
# Copy your dataset to data/raw/
copy my_dataset.json data\raw\bigvul.json
```

### 2. Dataset Format

BigVul JSON format:
```json
[
  {
    "id": "sample_001",
    "func": "source code here",
    "target": 1,
    "lang": "C",
    "cwe": "CWE-120",
    "severity": "high",
    "description": "vulnerability description"
  }
]
```

Devign JSON format:
```json
[
  {
    "id": "sample_001",
    "func": "source code here",
    "target": 1,
    "project": "linux",
    "commit_id": "abc123"
  }
]
```

---

## Performance Considerations

### Streaming

All loaders support streaming to handle large datasets:

```python
# Process in batches
for batch in loader.load_batch(batch_size=32):
    process_batch(batch)
```

### Memory Management

- Datasets are loaded incrementally
- No full dataset loading into memory
- Batch processing support
- Caching for processed data

---

## Next Phase Preview

**Phase 3** will add:
- Model training pipeline
- CodeBERT/GraphCodeBERT integration
- Training loop with evaluation
- Model checkpointing
- Metrics tracking (accuracy, precision, recall, F1)

---

## Troubleshooting

### Dataset Not Found

```
Error: Dataset file not found: bigvul
```

**Solution:** Ensure dataset file exists at `data/raw/bigvul.json`

### Invalid Format

```
Error: Unsupported format: .txt
```

**Solution:** Use supported formats (JSON, JSONL, CSV for BigVul; JSON for Devign)

### Validation Errors

```
Warning: Filtered out 5 invalid samples
```

**Solution:** Check code length and structure requirements

---

**Type `CONTINUE` to generate Phase 3: Model Training Pipeline**
