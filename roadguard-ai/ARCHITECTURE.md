# RoadGuard AI - System Architecture & Diagrams

## 🏗️ Overall System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        RoadGuard AI System                       │
└─────────────────────────────────────────────────────────────────┘

                          CLIENT LAYER
                              │
          ┌─────────────────────┴─────────────────────┐
          │                                           │
      ┌───▼────┐                               ┌────▼─────┐
      │ Browser │                               │ Mobile   │
      │Dashboard│   HTTP/REST                   │ App      │
      └───┬────┘                               └────┬─────┘
          │                                         │
          └─────────────────┬───────────────────────┘
                            │
                            ▼
                   ┌─────────────────┐
                   │   FastAPI       │ ← Load Balancer
                   │   (Port 8000)   │   in Production
                   └────────┬────────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
        ▼                   ▼                   ▼
    ┌────────┐          ┌─────────┐        ┌────────┐
    │  CNN   │          │ RAG     │        │ Health │
    │Manager │          │ Engine  │        │ Check  │
    └────┬───┘          └────┬────┘        └────────┘
         │                   │
    ┌────▼───────┐       ┌───▼──────────────┐
    │ PyTorch    │       │ Knowledge Base   │
    │ GPU/CPU    │       │ + Embeddings     │
    │ Inference  │       │ + FAISS Index    │
    └────────────┘       └─────────────────┘

                      DATA LAYER

    ┌──────────────────────────────────┐
    │  PostgreSQL (Optional)           │
    │  - Detection history             │
    │  - GPS coordinates               │
    │  - User actions                  │
    └──────────────────────────────────┘

    ┌──────────────────────────────────┐
    │  Cloud Storage (Optional)        │
    │  - Original images               │
    │  - Cached results                │
    │  - Model weights                 │
    └──────────────────────────────────┘
```

## 📊 CNN Architecture Deep-Dive

```
INPUT IMAGE (224 x 224 x 3)
        │
        ▼
    ┌───────────────────────────────────────┐
    │  Block 1: Conv (3→32 channels)       │
    │  ├─ Conv2d(3, 32, kernel=3)         │
    │  ├─ BatchNorm2d(32)                 │
    │  ├─ ReLU Activation                 │
    │  └─ MaxPool2d(2,2)                  │
    │  Output: 112 x 112 x 32             │
    └─────────┬───────────────────────────┘
              │
              ▼
    ┌───────────────────────────────────────┐
    │  Block 2: Conv (32→64 channels)      │
    │  ├─ Conv2d(32, 64, kernel=3)        │
    │  ├─ BatchNorm2d(64)                 │
    │  ├─ ReLU Activation                 │
    │  └─ MaxPool2d(2,2)                  │
    │  Output: 56 x 56 x 64               │
    └─────────┬───────────────────────────┘
              │
              ▼
    ┌───────────────────────────────────────┐
    │  Block 3: Conv (64→128 channels)     │
    │  ├─ Conv2d(64, 128, kernel=3)       │
    │  ├─ BatchNorm2d(128)                │
    │  ├─ ReLU Activation                 │
    │  └─ MaxPool2d(2,2)                  │
    │  Output: 28 x 28 x 128              │
    └─────────┬───────────────────────────┘
              │
              ▼
        FLATTEN LAYER
        (128 × 28 × 28 = 100,352)
              │
              ▼
    ┌───────────────────────────────────────┐
    │  Fully Connected Layer 1             │
    │  ├─ FC(100352, 256)                  │
    │  ├─ ReLU Activation                 │
    │  ├─ Dropout(0.5)                    │
    │  Output: 256                        │
    └─────────┬───────────────────────────┘
              │
              ▼
    ┌───────────────────────────────────────┐
    │  Fully Connected Layer 2             │
    │  ├─ FC(256, 4)                       │
    │  Output: 4 (logits)                  │
    └─────────┬───────────────────────────┘
              │
              ▼
         SOFTMAX
              │
              ▼
    PROBABILITY DISTRIBUTION (4 classes)
    - Normal Road:    0.02
    - Crack:         0.06
    - Pothole:       0.92
    - Severe:        0.00
```

## 🔄 Data Flow Pipeline

```
┌─────────────────────────────────────┐
│     USER UPLOADS IMAGE              │
│     (JPG/PNG via dashboard)         │
└──────────┬──────────────────────────┘
           │
           ▼
┌─────────────────────────────────────┐
│     FILE VALIDATION                 │
│     - Check MIME type               │
│     - Check size (<50MB)            │
└──────────┬──────────────────────────┘
           │
           ▼
┌─────────────────────────────────────┐
│     READ & DECODE                   │
│     - Load with OpenCV              │
│     - Convert to numpy array        │
└──────────┬──────────────────────────┘
           │
           ▼
┌─────────────────────────────────────┐
│     PREPROCESS                      │
│     - Resize to 224×224             │
│     - Normalize (ImageNet stats)    │
│     - Convert to tensor             │
└──────────┬──────────────────────────┘
           │
           ▼
┌─────────────────────────────────────┐
│     CNN INFERENCE                   │
│     - Forward pass through model    │
│     - Get class logits              │
│     - Compute probabilities         │
└──────────┬──────────────────────────┘
           │
           ▼
┌─────────────────────────────────────┐
│     PREDICTION RESULT               │
│     - damage_type: Pothole          │
│     - confidence: 0.92              │
│     - severity_score: 8/10          │
└──────────┬──────────────────────────┘
           │
           ▼
┌─────────────────────────────────────┐
│     RAG PIPELINE                    │
│     - Encode query (damage type)    │
│     - Search FAISS index            │
│     - Retrieve top-K docs           │
│     - Generate recommendations      │
└──────────┬──────────────────────────┘
           │
           ▼
┌─────────────────────────────────────┐
│     GENERATE RESPONSE               │
│     - Combine prediction + RAG      │
│     - Create action items           │
│     - Assign priority level         │
└──────────┬──────────────────────────┘
           │
           ▼
┌─────────────────────────────────────┐
│     RETURN JSON                     │
│     - status: "success"             │
│     - analysis: {...}               │
│     - recommendations: {...}        │
└──────────┬──────────────────────────┘
           │
           ▼
┌─────────────────────────────────────┐
│     FRONTEND DISPLAYS               │
│     - Damage type card              │
│     - Confidence bar                │
│     - Severity meter                │
│     - Action items                  │
│     - Knowledge base                │
└─────────────────────────────────────┘
```

## 🧠 RAG Pipeline Detail

```
QUERY: "Pothole damage"
       │
       ▼
┌──────────────────────────────────┐
│  Sentence Transformer            │
│  (all-MiniLM-L6-v2)              │
│  Input: "Pothole damage"         │
│  Output: 384-dim embedding       │
└────────────┬─────────────────────┘
             │
             ▼
┌──────────────────────────────────┐
│  FAISS Index                     │
│  (pre-computed embeddings)       │
│  - Normal Road: vec_0            │
│  - Crack: vec_1                  │
│  - Pothole: vec_2                │
│  - Severe: vec_3                 │
└────────────┬─────────────────────┘
             │
      K-Nearest Search (top_k=3)
             │
    ┌────────┴────────┬─────────┐
    │                 │         │
    ▼                 ▼         ▼
┌─────────────┐ ┌─────────┐ ┌────────┐
│Pothole Doc1 │ │ Repair  │ │ Priority│
│(Distance:0) │ │ Doc2    │ │  Doc3   │
└─────────────┘ │(Dist:1) │ │(Dist:2) │
                └─────────┘ └────────┘
    │                 │         │
    └────────┬────────┴────────┘
             │
             ▼
    RETRIEVED DOCUMENTS:
    1. "Potholes are holes in road surfaces..."
    2. "Emergency repair crew deployment..."
    3. "Priority: HIGH (Priority 2)"

    ACTION ITEMS GENERATED:
    ✓ Deploy emergency repair crew
    ✓ Install warning barriers immediately
    ✓ Complete patching within 48 hours
```

## 📈 Inference Performance Timeline

```
Request arrives
    │
    ├─ Load image: 5ms
    │
    ├─ Preprocess: 10ms
    │  ├─ Resize
    │  ├─ Normalize
    │  └─ Tensor conversion
    │
    ├─ CNN Forward Pass: 80ms [LARGEST]
    │  ├─ Conv blocks: 60ms
    │  ├─ Pooling: 10ms
    │  └─ FC layers: 10ms
    │
    ├─ Softmax & Argmax: 5ms
    │
    ├─ RAG Retrieval: 15ms
    │  ├─ Embedding: 8ms
    │  └─ FAISS search: 7ms
    │
    ├─ Generate Recs: 10ms
    │
    └─ JSON Response: 5ms

TOTAL: ~130ms on GPU
(~500ms on CPU)
```

## 🌐 Deployment Architecture Options

### Option 1: Single Server (Development)
```
┌──────────────────────────────┐
│    Single Machine            │
├──────────────────────────────┤
│ FastAPI + ML Model           │
│ SQLite (optional)            │
│ Local file storage           │
└──────────────────────────────┘
Suitable for: Testing, demos, prototypes
```

### Option 2: Docker Compose (Small Production)
```
┌─────────────────────────────────────┐
│    Docker Network                   │
├─────────────┬───────────┬───────────┤
│   API       │  Database │  Storage  │
│ (Port 8000) │ (Port 5432)│ (S3/Blob)│
└─────────────┴───────────┴───────────┘
Suitable for: Single city scale
```

### Option 3: Kubernetes (Enterprise)
```
┌──────────────────────────────────────────────┐
│         Kubernetes Cluster                   │
├──────────────┬──────────────┬────────────────┤
│   API Pods   │   DB Pods    │  Storage Pods  │
│ (Auto-scale) │ (Replicated) │ (Distributed) │
└──────────────┴──────────────┴────────────────┘
         │
         ├─ Load Balancer
         ├─ Monitoring (Prometheus)
         ├─ Logging (ELK)
         └─ Auto-scaling

Suitable for: Nationwide deployment
```

## 💾 Database Schema

```
road_damages TABLE
├── id (PRIMARY KEY)
├── image_path VARCHAR
├── damage_type VARCHAR
├── severity INTEGER
├── confidence FLOAT
├── latitude FLOAT
├── longitude FLOAT
├── bbox JSONB
├── timestamp DATETIME
└── status VARCHAR

users TABLE
├── id
├── username
├── email
├── role
└── created_at

sessions TABLE
├── id
├── user_id (FOREIGN KEY)
├── start_time
├── end_time
└── analysis_count
```

## 🔐 Security Layers

```
Client Request
    │
    ▼
┌─ HTTPS/TLS Encryption
│
├─ API Key Validation
│
├─ Request Validation
│
├─ Rate Limiting
│
├─ Input Sanitization
│
├─ SQL Injection Prevention
│
├─ CORS Policy Check
│
├─ Role-Based Access Control
│
└─ Audit Logging

Result: Secure Response
```

---

This visual documentation helps:
- 1️⃣ Understand system flow
- 2️⃣ Explain during interviews
- 3️⃣ Debug issues
- 4️⃣ Plan improvements
- 5️⃣ Scale architecture
