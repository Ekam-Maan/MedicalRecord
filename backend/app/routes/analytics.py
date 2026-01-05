from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from ..database import get_db
from ..models import User
from ..schemas import TrendResponse, GraphData, RecommendationsResponse
from .auth import get_current_user
from ..services.analytics import calculate_trends, get_graph_data
from ..services.recommendations import get_recommendations

router = APIRouter(prefix="/api/analytics", tags=["analytics"])

@router.get("/trends", response_model=TrendResponse)
def get_trends(
    test_name: Optional[str] = Query(None, description="Filter by specific test name"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get trend analysis for test results"""
    return calculate_trends(db, current_user.id, test_name)

@router.get("/graphs/{test_name}", response_model=GraphData)
def get_graph(
    test_name: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get graph data for a specific test"""
    data = get_graph_data(db, current_user.id, test_name)
    if not data:
        raise HTTPException(status_code=404, detail=f"No data found for test: {test_name}")
    return GraphData(**data)

@router.get("/recommendations", response_model=RecommendationsResponse)
def get_test_recommendations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get recommendations for next blood tests"""
    return get_recommendations(db, current_user.id)
