"""
Pydantic схемы для API Cognitive OS MVP
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum
import re

# Enums
class ProblemLevel(str, Enum):
    MATTER = "matter"
    LIFE = "life"
    UNKNOWN = "unknown"

class RecommendationPriority(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

class MetricTrend(str, Enum):
    UP = "up"
    DOWN = "down"
    STABLE = "stable"

# Request schemas
class ClassificationRequest(BaseModel):
    text: str = Field(..., min_length=3, max_length=1000, 
                      description="Текст проблемы для классификации")
    business_id: Optional[str] = Field(None, description="ID бизнеса (опционально)")
    
    @validator('text')
    def validate_text(cls, v):
        if not v or v.strip() == "":
            raise ValueError("Text cannot be empty")
        return v.strip()

class ProblemAnalysisRequest(BaseModel):
    problem_description: str = Field(..., min_length=10, max_length=2000,
                                     description="Детальное описание проблемы")
    business_context: Dict[str, Any] = Field(
        default_factory=lambda: {
            "industry": "unknown",
            "size": "small",
            "location": "ru"
        },
        description="Контекст бизнеса"
    )
    
class BusinessMetricsRequest(BaseModel):
    business_id: Optional[str] = None
    period_days: int = Field(30, ge=1, le=365, description="Период в днях")
    metrics: List[str] = Field(["sales", "traffic", "conversion"], 
                               description="Список метрик для получения")
    
class CausalAnalysisRequest(BaseModel):
    problem_description: str
    business_context: Dict[str, Any] = Field(default_factory=dict)
    include_metrics: bool = Field(True, description="Включать ли сбор метрик")
    
    @validator('problem_description')
    def validate_problem_description(cls, v):
        if len(v) < 10:
            raise ValueError("Problem description must be at least 10 characters")
        return v

# Response schemas
class HealthResponse(BaseModel):
    status: str
    version: str
    timestamp: str
    components: Dict[str, str]

class ClassificationResponse(BaseModel):
    level: str
    confidence: float = Field(..., ge=0.0, le=1.0)
    entities: List[str]
    keywords_found: List[str]
    explanation: str
    timestamp: str
    
    @validator('confidence')
    def round_confidence(cls, v):
        return round(v, 3)

class ProblemAnalysisResponse(BaseModel):
    analysis_id: str
    classification: Dict[str, Any]
    causal_analysis: Dict[str, Any]
    recommendations: List[Dict[str, Any]]
    summary: str
    timestamp: str
    
class BusinessMetricsResponse(BaseModel):
    business_id: Optional[str]
    period_days: int
    metrics: Dict[str, List[Dict[str, Any]]]
    timestamp: str
    
class CausalAnalysisResponse(BaseModel):
    problem: str
    analysis: Dict[str, Any]
    confidence: float
    primary_cause: Optional[Dict[str, Any]]
    causal_graph: List[Dict[str, Any]]
    timestamp: str

class RecommendationResponse(BaseModel):
    id: str
    title: str
    description: str
    priority: RecommendationPriority
    estimated_impact: str
    time_to_implement: str
    automation_possible: bool
    confidence: float = Field(0.7, ge=0.0, le=1.0)
    
class MetricResponse(BaseModel):
    name: str
    value: float
    change: float  # Процент изменения
    trend: MetricTrend
    unit: str = ""
    timestamp: str
    
class CausalLinkResponse(BaseModel):
    cause: str
    effect: str
    strength: float = Field(..., ge=0.0, le=1.0)
    confidence: float = Field(..., ge=0.0, le=1.0)
    type: str  # direct, inverse, lagged
    lag_days: int = 0
    evidence: List[str] = Field(default_factory=list)
    
class ErrorResponse(BaseModel):
    error: str
    message: str
    timestamp: str
    request_id: Optional[str] = None
    
class WebSocketMessage(BaseModel):
    type: str  # analysis_started, classification_result, causal_result, recommendation
    data: Dict[str, Any]
    timestamp: str
    
# Database schemas (для SQLAlchemy моделей)
class BusinessCreate(BaseModel):
    name: str
    industry: str
    size: str  # small, medium, large
    website: Optional[str] = None
    description: Optional[str] = None
    
    @validator('website')
    def validate_website(cls, v):
        if v and not re.match(r'^https?://', v):
            v = f'https://{v}'
        return v
    
class BusinessUpdate(BaseModel):
    name: Optional[str] = None
    industry: Optional[str] = None
    size: Optional[str] = None
    website: Optional[str] = None
    description: Optional[str] = None

# Analytics schemas
class AnalyticsFilter(BaseModel):
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    business_ids: Optional[List[str]] = None
    problem_levels: Optional[List[str]] = None
    min_confidence: float = Field(0.5, ge=0.0, le=1.0)
    
    @validator('start_date', 'end_date')
    def validate_date_format(cls, v):
        if v:
            try:
                datetime.fromisoformat(v.replace('Z', '+00:00'))
            except ValueError:
                raise ValueError("Date must be in ISO format")
        return v