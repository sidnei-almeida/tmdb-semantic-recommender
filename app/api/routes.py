"""
API routes for movie recommendations.
"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import List, Optional

from app.services.model_service import ModelService, get_model_service
from app.utils.json_sanitize import sanitize_for_json

router = APIRouter(tags=["recommendations"])


class RecommendationRequest(BaseModel):
    """Request model for movie recommendations."""

    synopsis: str = Field(
        ...,
        min_length=10,
        max_length=5000,
        description="Movie synopsis/overview",
    )
    genre: Optional[str] = Field(
        None,
        description='Movie genre(s), comma-separated (e.g. "Horror, Mystery, Thriller")',
    )
    year: Optional[int] = Field(
        None,
        ge=1888,
        le=2100,
        description="Release year",
    )
    title: Optional[str] = Field(
        None,
        max_length=200,
        description="Movie title",
    )
    top_k: int = Field(
        default=10,
        ge=1,
        le=50,
        description="Number of similar movies to return (default: 10)",
    )


class MovieRecommendation(BaseModel):
    """Movie recommendation response model."""

    movie_id: int = Field(..., description="TMDB movie ID")
    similarity_score: float = Field(..., description="Cosine similarity score (0.0 to 1.0)")
    title: Optional[str] = Field(None, description="Movie title")
    overview: Optional[str] = Field(None, description="Movie overview/synopsis")


class RecommendationResponse(BaseModel):
    """Recommendation endpoint response model."""

    query: str = Field(..., description="Query text used for embedding")
    recommendations: List[MovieRecommendation] = Field(
        ...,
        description="List of recommended movies",
    )
    count: int = Field(..., description="Number of recommendations returned")


@router.post(
    "/recommend",
    response_model=RecommendationResponse,
    summary="Get movie recommendations",
    description="Retrieval engine that returns similar movies based on synopsis and optional metadata context.",
)
async def get_recommendations(
    request: RecommendationRequest,
    model_service: ModelService = Depends(get_model_service),
) -> RecommendationResponse:
    """
    Get movie recommendations from a synopsis and optional metadata context.

    Args:
        request: Recommendation request
        model_service: Injected model service dependency

    Returns:
        RecommendationResponse with query, recommendations, and count

    Raises:
        HTTPException: If model is not loaded or processing fails
    """
    if not model_service.is_loaded:
        raise HTTPException(
            status_code=503,
            detail="Model service is not loaded. Please try again later.",
        )

    try:
        result = model_service.recommend(
            synopsis=request.synopsis,
            genre=request.genre,
            year=request.year,
            title=request.title,
            top_k=request.top_k,
        )

        sanitized = sanitize_for_json(result)
        return sanitized

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing request: {str(e)}",
        )
