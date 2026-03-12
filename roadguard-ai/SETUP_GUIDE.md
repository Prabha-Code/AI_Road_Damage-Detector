# 🚀 SETUP GUIDE - RoadGuard AI

This guide will help you get RoadGuard AI up and running in 5 minutes.

## Prerequisites

- **Python 3.9+** - [Download](https://www.python.org/downloads/)
- **pip** - Usually comes with Python
- **Git** - [Download](https://git-scm.com/)

## Step-by-Step Setup

### Step 1: Clone or Download Project

```bash
# Clone via Git
git clone https://github.com/yourusername/roadguard-ai.git
cd roadguard-ai

# OR just download and extract the ZIP file
```

### Step 2: Create Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- FastAPI (web server)
- PyTorch (deep learning)
- OpenCV (image processing)
- FAISS (vector search)
- And more...

**If you have GPU (CUDA):**
```bash
# Install GPU version of PyTorch
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### Step 4: Start the API Server

```bash
cd backend
python main.py
```

You should see:
```
============================================================
RoadGuard AI - Starting Server
============================================================
📍 API Documentation: http://127.0.0.1:8000/docs
📍 Server: http://127.0.0.1:8000
============================================================
```

### Step 5: Open the Dashboard

**Option A: Direct File (Simple)**
```bash
# In your browser, open:
file:///path/to/roadguard-ai/frontend/index.html
```

**Option B: Local Server (Recommended)**

Open a NEW terminal and run:

**Windows:**
```bash
cd frontend
python -m http.server 8080
```

**Linux/macOS:**
```bash
cd frontend
python3 -m http.server 8080
```

Then visit: `http://localhost:8080`

## 🎯 Testing

### Test 1: Check API Health

```bash
curl http://127.0.0.1:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:45.123456",
  "models_loaded": true
}
```

### Test 2: View API Documentation

Visit: `http://127.0.0.1:8000/docs`

You'll see interactive API documentation. Click "Try it out" to test endpoints.

### Test 3: Upload a Test Image

```bash
curl -X POST "http://127.0.0.1:8000/analyze-road" \
  -F "file=@test_image.jpg"
```

## 📦 Training Your Own Model

### Option 1: Download Pre-trained Model

We'll soon provide pre-trained weights. For now, proceed to Option 2.

### Option 2: Train from Scratch

1. **Prepare dataset:**
   ```
   dataset/
   ├── Normal Road/
   ├── Crack/
   ├── Pothole/
   └── Severe Damage/
   ```

   [Download sample data](https://github.com/sekilab/RDD2020)

2. **Run training:**
   ```bash
   cd ml_model
   python train_model.py
   ```

   This creates `road_damage_model.pth` (~8 MB)

3. **Training time:**
   - **GPU**: 15-20 minutes
   - **CPU**: 2-3 hours

## 🐛 Troubleshooting

### ❌ "ModuleNotFoundError: No module named 'torch'"

**Solution:**
```bash
pip install -r requirements.txt
```

### ❌ "Port 8000 already in use"

**Solution:**
```bash
python main.py --port=8001
```

Or kill the process using port 8000:

**Windows:**
```bash
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

**Linux/macOS:**
```bash
lsof -i :8000
kill -9 <PID>
```

### ❌ "CUDA out of memory"

**Solution:** Use CPU instead
```python
# In backend/main.py, change:
device = torch.device("cpu")
```

### ❌ "Model file not found"

**Solution:** Train the model
```bash
cd ml_model
python train_model.py
```

### ❌ "Dashboard won't load"

**Check:**
1. API server is running: `curl http://127.0.0.1:8000/health`
2. Frontend is served from correct path
3. Browser console for JavaScript errors (F12)

## 📝 Project File Guide

```
roadguard-ai/
├── ml_model/
│   ├── road_damage_cnn.py      ← Model architecture
│   ├── train_model.py          ← Run to train model
│   ├── predictor.py            ← Inference engine
│   └── *.pth                   ← Saved weights (after training)
│
├── backend/
│   ├── main.py                 ← Run this to start API
│   ├── rag_engine.py           ← Knowledge retrieval
│   └── schemas.py              ← Data validation
│
├── frontend/
│   ├── index.html              ← Main UI page
│   ├── app.js                  ← Logic
│   └── style.css               ← Styling
│
├── rag_data/
│   └── road_repair_knowledge.txt ← Domain knowledge
│
└── requirements.txt            ← Dependencies
```

## 🎓 Learning Path

### Beginner: Run & Understand
1. Follow setup steps above
2. Upload some test images
3. Explore the code comments
4. Check API docs at `/docs`

### Intermediate: Customize
1. Edit `road_repair_knowledge.txt` with your domain knowledge
2. Modify CNN architecture in `road_damage_cnn.py`
3. Train model with your own dataset
4. Customize dashboard styling in `style.css`

### Advanced: Deploy
1. Containerize with Docker
2. Deploy to cloud (Azure, AWS, GCP)
3. Add database integration
4. Implement monitoring/logging

## 🌐 Next Steps

1. **Add your API key** for LLM integration (optional)
2. **Prepare dataset** for model training
3. **Deploy to cloud** for production use
4. **Share on GitHub** for portfolio

## 📚 Resources

- **PyTorch Tutorial**: https://pytorch.org/tutorials/
- **FastAPI Guide**: https://fastapi.tiangolo.com/
- **Computer Vision**: https://www.deeplearning.ai/
- **Road Damage Dataset**: https://github.com/sekilab/RDD2020

## ✅ Checklist

- [ ] Python 3.9+ installed
- [ ] Virtual environment created
- [ ] Dependencies installed
- [ ] API server running
- [ ] Dashboard loads in browser
- [ ] Test image analysis works
- [ ] Model can be trained
- [ ] All endpoints respond

## 🆘 Still Having Issues?

1. Check the logs in terminal
2. Read error messages carefully
3. Search on Stack Overflow
4. Check GitHub Issues
5. Ask for help in GitHub Discussions

---

**Need Help?** Open an issue on GitHub or check the README.md for more details.

Happy building! 🚀
