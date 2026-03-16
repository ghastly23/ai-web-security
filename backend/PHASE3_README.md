# Phase 3: Model Training Pipeline

## Overview

Phase 3 implements a complete machine learning training pipeline using CodeBERT for vulnerability detection. The system includes tokenization, model architecture, training loop, evaluation metrics, and checkpointing.

---

## Features Added

- ✅ CodeBERT integration from HuggingFace
- ✅ Custom vulnerability classifier architecture
- ✅ PyTorch training pipeline
- ✅ Code tokenization with truncation and padding
- ✅ Training and validation dataloaders
- ✅ Comprehensive evaluation metrics (accuracy, precision, recall, F1)
- ✅ Model checkpointing and saving
- ✅ Early stopping mechanism
- ✅ Learning rate scheduling
- ✅ Gradient clipping
- ✅ Training API endpoints
- ✅ Progress tracking with tqdm

---

## Architecture

```
app/
├── ml/
│   ├── __init__.py
│   ├── config.py                  # Model configuration
│   ├── models/
│   │   ├── __init__.py
│   │   └── classifier.py          # VulnerabilityClassifier
│   ├── tokenization/
│   │   ├── __init__.py
│   │   └── tokenizer.py           # CodeTokenizer
│   └── training/
│       ├── __init__.py
│       ├── trainer.py             # VulnerabilityTrainer
│       ├── dataset.py             # PyTorch Dataset
│       └── metrics.py             # Metrics calculation
└── api/
    └── routes/
        └── training.py            # Training API

model_weights/                     # Saved models
├── checkpoint-epoch-1/
├── checkpoint-epoch-2/
└── final_model/
    ├── model.pt
    ├── config.json
    └── tokenizer files
```

---

## Model Architecture

### VulnerabilityClassifier

```
Input Code
    ↓
Tokenization (CodeBERT Tokenizer)
    ↓
CodeBERT Encoder (768-dim)
    ↓
[CLS] Token Pooling
    ↓
Dropout (0.1)
    ↓
Linear Classifier (768 → 2)
    ↓
Output (Safe/Vulnerable)
```

**Key Components:**
- Pre-trained CodeBERT encoder (microsoft/codebert-base)
- Classification head with dropout
- Binary classification (safe vs vulnerable)
- 768-dimensional hidden representations

---

## Training Configuration

### Default Settings

```python
ModelConfig(
    model_name="microsoft/codebert-base",
    num_labels=2,
    hidden_size=768,
    dropout=0.1,
    
    max_length=512,
    batch_size=16,
    eval_batch_size=32,
    learning_rate=2e-5,
    num_epochs=5,
    
    warmup_steps=500,
    weight_decay=0.01,
    max_grad_norm=1.0,
    
    early_stopping_patience=3,
    device="cpu"  # or "cuda"
)
```

### Configurable Parameters

| Parameter | Description | Default | Range |
|-----------|-------------|---------|-------|
| num_epochs | Training epochs | 5 | 1-100 |
| batch_size | Training batch size | 16 | 1-128 |
| learning_rate | Learning rate | 2e-5 | >0 |
| max_length | Max sequence length | 512 | 128-1024 |
| dropout | Dropout rate | 0.1 | 0.0-1.0 |
| warmup_steps | LR warmup steps | 500 | ≥0 |
| weight_decay | Weight decay | 0.01 | ≥0 |

---

## Training Pipeline

### 1. Data Preparation

```python
# Load dataset
loader = dataset_service.load_dataset("bigvul")
samples = list(loader.load())

# Preprocess
samples = dataset_service.preprocess_samples(samples)

# Split
train_samples = samples[:split_idx]
val_samples = samples[split_idx:]
```

### 2. Tokenization

```python
tokenizer = CodeTokenizer(config)
encoded = tokenizer.tokenize(code, max_length=512)
# Returns: input_ids, attention_mask
```

### 3. Training Loop

```python
trainer = VulnerabilityTrainer(config)
results = trainer.train(train_samples, val_samples)
```

**Per Epoch:**
1. Forward pass through model
2. Calculate loss (CrossEntropyLoss)
3. Backward pass
4. Gradient clipping
5. Optimizer step
6. Scheduler step
7. Validation
8. Metrics calculation
9. Checkpoint saving

### 4. Evaluation

**Metrics Calculated:**
- Accuracy: Overall correctness
- Precision: True positives / (True positives + False positives)
- Recall: True positives / (True positives + False negatives)
- F1 Score: Harmonic mean of precision and recall

**Target Performance:**
- Accuracy: >85%
- F1 Score: >0.85

---

## API Endpoints

### Start Training

**POST** `/api/v1/training/start`

Start model training in background.

**Request:**
```json
{
  "dataset_name": "bigvul",
  "train_split": 0.8,
  "num_epochs": 5,
  "batch_size": 16,
  "learning_rate": 2e-5,
  "max_length": 512
}
```

**Response:**
```json
{
  "message": "Training started",
  "job_id": "training_001",
  "status": "started"
}
```

### Get Training Status

**GET** `/api/v1/training/status`

Get current training status.

**Response:**
```json
{
  "is_training": true,
  "current_epoch": 2,
  "total_epochs": 5,
  "status": "training"
}
```

### Stop Training

**POST** `/api/v1/training/stop`

Stop current training.

**Response:**
```json
{
  "message": "Training stop requested"
}
```

### List Models

**GET** `/api/v1/training/models`

List trained models.

**Response:**
```json
{
  "models": [
    {
      "name": "final_model",
      "path": "model_weights/final_model",
      "has_checkpoint": false,
      "has_model": true
    }
  ],
  "total": 1
}
```

---

## Usage Examples

### Option 1: Standalone Script

```bash
cd backend
venv\Scripts\activate
python train_model.py
```

This will:
1. Load BigVul dataset
2. Preprocess samples
3. Split into train/val
4. Train for 3 epochs
5. Save model to `model_weights/final_model`

### Option 2: API

```bash
# Start server
python main.py

# In another terminal, start training
curl -X POST http://localhost:8080/api/v1/training/start \
  -H "Content-Type: application/json" \
  -d '{
    "dataset_name": "bigvul",
    "num_epochs": 5,
    "batch_size": 16
  }'

# Check status
curl http://localhost:8080/api/v1/training/status
```

### Option 3: Python Code

```python
from pathlib import Path
from app.dataset import DatasetService
from app.ml import ModelConfig, VulnerabilityTrainer

# Load data
service = DatasetService(Path("data/raw"), Path("data/cache"))
loader = service.load_dataset("bigvul")
samples = list(loader.load())

# Split
train = samples[:int(len(samples) * 0.8)]
val = samples[int(len(samples) * 0.8):]

# Configure
config = ModelConfig(num_epochs=5, batch_size=16)

# Train
trainer = VulnerabilityTrainer(config)
results = trainer.train(train, val)

print(f"Best F1: {results['best_metrics']['f1']:.4f}")
```

---

## Model Checkpointing

### Automatic Checkpoints

Checkpoints are saved every `save_steps` during training:

```
model_weights/
├── checkpoint-epoch-1/
│   └── checkpoint.pt
├── checkpoint-epoch-2/
│   └── checkpoint.pt
└── final_model/
    ├── model.pt
    ├── config.json
    └── tokenizer files
```

### Checkpoint Contents

```python
{
    "epoch": 2,
    "model_state_dict": {...},
    "optimizer_state_dict": {...},
    "scheduler_state_dict": {...},
    "metrics": {
        "accuracy": 0.87,
        "precision": 0.85,
        "recall": 0.89,
        "f1": 0.87
    },
    "config": {...}
}
```

### Loading Checkpoint

```python
trainer = VulnerabilityTrainer(config)
trainer.load_checkpoint("model_weights/checkpoint-epoch-2/checkpoint.pt")
```

---

## Early Stopping

Training stops automatically if no improvement for N epochs:

**Configuration:**
```python
config = ModelConfig(
    early_stopping_patience=3,      # Wait 3 epochs
    early_stopping_threshold=0.001  # Min improvement
)
```

**Behavior:**
- Tracks best F1 score
- Stops if no improvement for `patience` epochs
- Saves best model automatically

---

## Evaluation Metrics

### Metrics Calculated

```python
{
    "accuracy": 0.8750,
    "precision": 0.8571,
    "recall": 0.8889,
    "f1": 0.8727
}
```

### Confusion Matrix

```
                Predicted
              Safe  Vulnerable
Actual Safe    TN      FP
    Vulnerable FN      TP
```

### Per-Class Metrics

```python
{
    "safe": {
        "precision": 0.85,
        "recall": 0.87,
        "support": 100
    },
    "vulnerable": {
        "precision": 0.88,
        "recall": 0.86,
        "support": 120
    }
}
```

---

## Performance Optimization

### GPU Training

```python
config = ModelConfig(device="cuda")
```

Requires:
- NVIDIA GPU
- CUDA toolkit
- PyTorch with CUDA support

### Batch Size Tuning

- Larger batch size = faster training, more memory
- Smaller batch size = slower training, less memory
- Recommended: 16-32 for GPU, 4-8 for CPU

### Gradient Accumulation

```python
config = ModelConfig(
    batch_size=8,
    gradient_accumulation_steps=2  # Effective batch size = 16
)
```

---

## Troubleshooting

### Out of Memory

**Error:** `RuntimeError: CUDA out of memory`

**Solutions:**
- Reduce batch_size
- Reduce max_length
- Use gradient_accumulation_steps
- Use CPU instead of GPU

### Slow Training

**Issue:** Training takes too long

**Solutions:**
- Use GPU (cuda device)
- Increase batch_size
- Reduce num_epochs
- Use smaller dataset

### Poor Performance

**Issue:** Low accuracy/F1 score

**Solutions:**
- Train for more epochs
- Adjust learning_rate
- Use more training data
- Check data quality
- Adjust class weights for imbalanced data

### Model Not Loading

**Error:** `FileNotFoundError: model.pt not found`

**Solution:** Ensure training completed successfully and model was saved

---

## Next Phase Preview

**Phase 4** will add:
- Real-time vulnerability detection service
- Model inference API
- Batch prediction
- Confidence scores
- Vulnerability type classification
- Integration with code analysis

---

## Training Tips

1. **Start Small:** Test with 1-2 epochs first
2. **Monitor Metrics:** Watch for overfitting (train loss << val loss)
3. **Save Checkpoints:** Enable frequent checkpointing
4. **Use Validation:** Always use validation set
5. **GPU Recommended:** Training is much faster on GPU
6. **Data Quality:** Clean data = better model

---

## Expected Results

With default configuration on BigVul dataset:

| Metric | Expected Value |
|--------|---------------|
| Accuracy | 85-90% |
| Precision | 83-88% |
| Recall | 85-90% |
| F1 Score | 85-89% |
| Training Time (CPU) | 30-60 min |
| Training Time (GPU) | 5-10 min |

---

**Type `CONTINUE` to generate Phase 4: Vulnerability Detection Service**
