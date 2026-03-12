"""
RoadGuard AI - Data Models and Schemas
"""

from pydantic import BaseModel, Field
from typing import Dict, List, Optional
from datetime import datetime


# ============================================================================
# Request/Response Models
# ============================================================================

class DamageAnalysis(BaseModel):
    """Road damage analysis results."""

    damage_type: str = Field(..., example="Pothole")
    confidence: float = Field(..., ge=0, le=1, example=0.92)
    severity_score: int = Field(..., ge=0, le=10, example=8)
    class_probabilities: Dict[str, float] = Field(
        ...,
        example={
            "Normal Road": 0.02,
            "Crack": 0.04,
            "Pothole": 0.92,
            "Severe Damage": 0.02
        }
    )

    class Config:
        schema_extra = {
            "example": {
                "damage_type": "Pothole",
                "confidence": 0.92,
                "severity_score": 8,
                "class_probabilities": {
                    "Normal Road": 0.02,
                    "Crack": 0.04,
                    "Pothole": 0.92,
                    "Severe Damage": 0.02
                }
            }
        }


class Recommendations(BaseModel):
    """Repair recommendations."""

    priority: str = Field(..., example="HIGH (Priority 2)")
    action_items: List[str] = Field(
        ...,
        example=[
            "Deploy emergency repair crew",
            "Install warning barriers immediately"
        ]
    )
    repair_guidelines: List[str] = Field(
        ...,
        example=[
            "Potholes are dangerous holes in road surfaces",
            "Immediate patching using asphalt mix is recommended"
        ]
    )

    class Config:
        schema_extra = {
            "example": {
                "priority": "HIGH (Priority 2)",
                "action_items": [
                    "Deploy emergency repair crew",
                    "Install warning barriers immediately"
                ],
                "repair_guidelines": [
                    "Potholes are dangerous holes in road surfaces",
                    "Immediate patching using asphalt mix is recommended"
                ]
            }
        }


class AnalysisResponse(BaseModel):
    """Complete analysis response."""

    status: str = Field("success", example="success")
    timestamp: datetime = Field(default_factory=datetime.now)
    image_name: str = Field(..., example="road_image.jpg")
    analysis: DamageAnalysis
    recommendations: Recommendations

    class Config:
        schema_extra = {
            "example": {
                "status": "success",
                "timestamp": "2024-01-15T10:30:45.123456",
                "image_name": "road_image.jpg",
                "analysis": {
                    "damage_type": "Pothole",
                    "confidence": 0.92,
                    "severity_score": 8,
                    "class_probabilities": {
                        "Normal Road": 0.02,
                        "Crack": 0.04,
                        "Pothole": 0.92,
                        "Severe Damage": 0.02
                    }
                },
                "recommendations": {
                    "priority": "HIGH (Priority 2)",
                    "action_items": [
                        "Deploy emergency repair crew",
                        "Install warning barriers immediately"
                    ],
                    "repair_guidelines": [
                        "Potholes are dangerous holes in road surfaces"
                    ]
                }
            }
        }


class HealthResponse(BaseModel):
    """Health check response."""

    status: str = Field("healthy", example="healthy")
    timestamp: datetime = Field(default_factory=datetime.now)
    models_loaded: bool = Field(..., example=True)


class BatchAnalysisResult(BaseModel):
    """Single result in batch analysis."""

    image_name: str
    status: str = Field("success", example="success")
    analysis: Optional[DamageAnalysis] = None
    priority: Optional[str] = None
    error: Optional[str] = None


class BatchAnalysisResponse(BaseModel):
    """Batch analysis response."""

    status: str = Field("completed", example="completed")
    total_images: int = Field(..., example=5)
    timestamp: datetime = Field(default_factory=datetime.now)
    results: List[BatchAnalysisResult]


class APIInfoResponse(BaseModel):
    """API information response."""

    name: str = Field("RoadGuard AI")
    description: str = Field("Intelligent Road Damage Detection System")
    version: str = Field("1.0.0")
    model: str = Field("CNN + RAG Pipeline")
    damage_classes: List[str] = Field([
        "Normal Road",
        "Crack",
        "Pothole",
        "Severe Damage"
    ])
    features: List[str] = Field([
        "Real-time damage detection",
        "Severity scoring",
        "Automated repair recommendations",
        "Priority-based categorization"
    ])


# ============================================================================
# Error Models
# ============================================================================

class ErrorResponse(BaseModel):
    """Error response model."""

    status: str = Field("error")
    detail: str = Field(..., example="Image file is invalid")
    timestamp: datetime = Field(default_factory=datetime.now)


# ============================================================================
# Configuration Models
# ============================================================================

class ModelConfig(BaseModel):
    """Model configuration."""

    model_path: str = "road_damage_model.pth"
    device: str = "cuda"  # or "cpu"
    input_size: int = 224
    num_classes: int = 4
    confidence_threshold: float = 0.5


class RAGConfig(BaseModel):
    """RAG engine configuration."""

    knowledge_base_path: str = "rag_data/road_repair_knowledge.txt"
    embedding_model: str = "all-MiniLM-L6-v2"
    top_k_docs: int = 3


# ============================================================================
# User Management Models
# ============================================================================

class UserCreate(BaseModel):
    """User registration model."""

    username: str = Field(..., min_length=3, max_length=50, example="inspector_jane")
    email: str = Field(..., example="jane.doe@city.gov")
    password: str = Field(..., min_length=8, example="securePass123!")
    full_name: Optional[str] = Field(None, example="Jane Doe")
    organization: Optional[str] = Field(None, example="City Infrastructure Dept")


class UserLogin(BaseModel):
    """User login model."""

    username: str = Field(..., example="inspector_jane")
    password: str = Field(..., example="securePass123!")


class UserResponse(BaseModel):
    """User response model."""

    id: int = Field(..., example=1)
    username: str = Field(..., example="inspector_jane")
    email: str = Field(..., example="jane.doe@city.gov")
    full_name: Optional[str] = Field(None, example="Jane Doe")
    organization: Optional[str] = Field(None, example="City Infrastructure Dept")
    created_at: datetime = Field(default_factory=datetime.now)
    is_active: bool = Field(True, example=True)


class TokenResponse(BaseModel):
    """Authentication token response."""

    access_token: str = Field(..., example="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...")
    token_type: str = Field("bearer", example="bearer")
    expires_in: int = Field(3600, example=3600)
    user: UserResponse


# ============================================================================
# Advanced Analysis Models
# ============================================================================

class DamageLocation(BaseModel):
    """Damage location coordinates."""

    x: int = Field(..., ge=0, example=150)
    y: int = Field(..., ge=0, example=200)
    width: Optional[int] = Field(None, ge=0, example=50)
    height: Optional[int] = Field(None, ge=0, example=30)


class IndividualDamage(BaseModel):
    """Individual damage detection."""

    id: int = Field(..., ge=1, example=1)
    type: str = Field(..., example="Pothole")
    confidence: float = Field(..., ge=0, le=1, example=0.89)
    severity: int = Field(..., ge=0, le=10, example=7)
    location: DamageLocation
    area: Optional[float] = Field(None, ge=0, example=2500.5)


class MultiDamageAnalysis(BaseModel):
    """Multi-damage analysis results."""

    total_damages: int = Field(..., ge=0, example=3)
    damages: List[IndividualDamage] = Field(..., min_items=0)
    primary_damage: DamageAnalysis
    image_dimensions: Dict[str, int] = Field(..., example={"width": 640, "height": 480})


# ============================================================================
# Analytics and Reporting Models
# ============================================================================

class AnalyticsData(BaseModel):
    """Analytics dashboard data."""

    total_analyses: int = Field(..., example=150)
    damage_types: Dict[str, int] = Field(..., example={"Crack": 45, "Pothole": 32})
    priority_distribution: Dict[str, int] = Field(..., example={"CRITICAL": 12, "HIGH": 28})
    monthly_trend: List[Dict[str, any]] = Field(..., example=[{"month": "Jan", "count": 20}])
    severity_scores: List[int] = Field(..., example=[2, 7, 10, 5, 8])


class ReportRequest(BaseModel):
    """Report generation request."""

    report_type: str = Field(..., example="monthly")
    date_range: Optional[Dict[str, str]] = Field(None, example={"start": "2024-01-01", "end": "2024-01-31"})
    filters: Optional[Dict[str, any]] = Field(None, example={"priority": "HIGH", "location": "Downtown"})
    format: str = Field("pdf", example="csv")


class IssueReport(BaseModel):
    """Issue tracking report."""

    issue_id: str = Field(..., example="ISS-2024-001")
    location: str = Field(..., example="Main St & 5th Ave")
    damage_type: str = Field(..., example="Pothole")
    severity: int = Field(..., ge=0, le=10, example=8)
    priority: str = Field(..., example="HIGH")
    status: str = Field("open", example="in_progress")
    reported_by: str = Field(..., example="inspector_jane")
    reported_at: datetime = Field(default_factory=datetime.now)
    estimated_cost: Optional[float] = Field(None, example=1500.00)
    repair_deadline: Optional[datetime] = Field(None)
    similarity_threshold: float = 0.5


class APIConfig(BaseModel):
    """API configuration."""

    host: str = "127.0.0.1"
    port: int = 8000
    reload: bool = True
    cors_origins: List[str] = ["*"]
    max_upload_size: int = 50 * 1024 * 1024  # 50 MB
