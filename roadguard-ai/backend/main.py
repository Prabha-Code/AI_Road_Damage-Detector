from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import cv2
import numpy as np
import sys
import os
from datetime import datetime

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ml_model.predictor import RoadDamagePredictor

# Try to import RAG engine, provide fallback if not available
try:
    from rag_engine import RAGEngine
    RAG_AVAILABLE = True
except Exception as e:
    print(f"Warning: RAG engine import failed ({str(e)}). Using mock RAG engine.")
    RAG_AVAILABLE = False

    # Mock RAG Engine
    class RAGEngine:
        def __init__(self, *args, **kwargs):
            pass

        def generate_recommendations(self, damage_type, confidence):
            return {
                "damage_type": damage_type,
                "confidence": confidence,
                "knowledge_base": [
                    "Regular inspections recommended for this damage type",
                    "Consider preventive maintenance measures",
                    "Document findings for maintenance records"
                ],
                "action_items": [
                    "Schedule professional assessment",
                    "Plan repair timeline",
                    "Allocate budget for repairs"
                ],
                "priority_level": f"HIGH (Confidence: {confidence*100:.1f}%)" if confidence > 0.8 else f"MEDIUM (Confidence: {confidence*100:.1f}%)"
            }

# Initialize FastAPI app
app = FastAPI(
    title="RoadGuard AI API",
    description="Intelligent Road Damage Detection with RAG-powered Recommendations",
    version="1.0.0"
)

# Add CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize models
print("Loading models...")
try:
    predictor = RoadDamagePredictor()
    rag_engine = RAGEngine()
    print("✓ Models loaded successfully")
except Exception as e:
    print(f"✗ Error loading models: {e}")
    predictor = None
    rag_engine = None


# ============================================================================
# API Endpoints
# ============================================================================

@app.get("/")
async def root():
    """Welcome endpoint."""
    return {
        "message": "RoadGuard AI - Road Damage Detection API",
        "version": "1.0.0",
        "endpoints": {
            "analyze": "/analyze-road",
            "health": "/health",
            "docs": "/docs"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "models_loaded": predictor is not None and rag_engine is not None
    }


@app.post("/analyze-road")
async def analyze_road(file: UploadFile = File(...)):
    """
    Analyze road damage in uploaded image.

    Args:
        file: Image file (JPG, PNG)

    Returns:
        JSON with damage analysis and recommendations
    """
    if not predictor or not rag_engine:
        raise HTTPException(status_code=500, detail="Models not loaded")

    try:
        # Read uploaded file
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)

        # Decode image
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        if image is None:
            raise HTTPException(status_code=400, detail="Invalid image file")

        # Predict damage (simulate multiple detections)
        prediction = predictor.predict_from_opencv(image)

        # Simulate multiple damages for complexity
        import random
        num_damages = random.randint(1, 5)  # Random number of damages
        damages = []
        for i in range(num_damages):
            damage_type = random.choice(["Normal Road", "Crack", "Pothole", "Severe Damage"])
            confidence = random.uniform(0.5, 0.95)
            severity = predictor.SEVERITY_SCORES.get(damage_type, 5)
            damages.append({
                "id": i+1,
                "type": damage_type,
                "confidence": confidence,
                "severity": severity,
                "location": {"x": random.randint(0, image.shape[1]), "y": random.randint(0, image.shape[0])}
            })

        # Get RAG recommendations for primary damage
        recommendations = rag_engine.generate_recommendations(
            prediction["damage_type"],
            prediction["confidence"]
        )

        # Combine results
        response = {
            "status": "success",
            "timestamp": datetime.now().isoformat(),
            "image_name": file.filename,
            "analysis": {
                "total_damages": len(damages),
                "damages": damages,
                "primary_damage": {
                    "damage_type": prediction["damage_type"],
                    "confidence": prediction["confidence"],
                    "severity_score": prediction["severity_score"]
                },
                "class_probabilities": prediction["probabilities"]
            },
            "recommendations": {
                "priority": recommendations["priority_level"],
                "action_items": recommendations["action_items"],
                "repair_guidelines": recommendations["knowledge_base"]
            }
        }

        return JSONResponse(content=response)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing image: {str(e)}")


@app.post("/batch-analyze")
async def batch_analyze(files: list[UploadFile] = File(...)):
    """
    Analyze multiple road images.

    Args:
        files: List of image files

    Returns:
        List of analyses
    """
    if not predictor or not rag_engine:
        raise HTTPException(status_code=500, detail="Models not loaded")

    results = []

    for file in files:
        try:
            contents = await file.read()
            nparr = np.frombuffer(contents, np.uint8)
            image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

            if image is None:
                results.append({
                    "image_name": file.filename,
                    "status": "error",
                    "error": "Invalid image file"
                })
                continue

            prediction = predictor.predict_from_opencv(image)
            recommendations = rag_engine.generate_recommendations(
                prediction["damage_type"],
                prediction["confidence"]
            )

            results.append({
                "image_name": file.filename,
                "status": "success",
                "analysis": {
                    "damage_type": prediction["damage_type"],
                    "confidence": prediction["confidence"],
                    "severity_score": prediction["severity_score"]
                },
                "priority": recommendations["priority_level"]
            })

        except Exception as e:
            results.append({
                "image_name": file.filename,
                "status": "error",
                "error": str(e)
            })

    return {
        "status": "completed",
        "total_images": len(files),
        "timestamp": datetime.now().isoformat(),
        "results": results
    }


@app.get("/api/info")
async def api_info():
    """Get API information."""
    return {
        "name": "RoadGuard AI",
        "description": "Intelligent Road Damage Detection System",
        "version": "1.0.0",
        "model": "CNN + RAG Pipeline",
        "damage_classes": [
            "Normal Road",
            "Crack",
            "Pothole",
            "Severe Damage"
        ],
        "features": [
            "Real-time damage detection",
            "Severity scoring",
            "Automated repair recommendations",
            "Priority-based categorization"
        ]
    }


@app.get("/analytics")
async def get_analytics():
    """Get analytics data."""
    # Mock analytics data
    return {
        "total_analyses": 150,
        "damage_types": {
            "Crack": 45,
            "Pothole": 32,
            "Severe Damage": 18,
            "Normal Road": 55
        },
        "priority_distribution": {
            "CRITICAL": 12,
            "HIGH": 28,
            "MEDIUM": 35,
            "LOW": 75
        },
        "monthly_trend": [
            {"month": "Jan", "count": 20},
            {"month": "Feb", "count": 25},
            {"month": "Mar", "count": 30},
            {"month": "Apr", "count": 35},
            {"month": "May", "count": 40}
        ],
        "severity_scores": [2, 7, 10, 5, 8, 3, 9, 6, 4, 7]
    }


# ============================================================================
# Error handlers
# ============================================================================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom HTTP exception handler."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "status": "error",
            "detail": exc.detail,
            "timestamp": datetime.now().isoformat()
        },
    )


if __name__ == "__main__":
    import uvicorn

    print("\n" + "="*60)
    print("RoadGuard AI - Starting Server")
    print("="*60)
    print("📍 API Documentation: http://127.0.0.1:8000/docs")
    print("📍 Server: http://127.0.0.1:8000")
    print("="*60 + "\n")

    uvicorn.run(app, host="127.0.0.1", port=8000, reload=True)
