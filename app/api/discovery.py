"""
Discovery API
Endpoints for natural language data discovery.
"""

from fastapi import APIRouter, Depends, Query, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connection import get_db
from app.services.discovery_service import discovery_service

router = APIRouter()


class DiscoveryRequest(BaseModel):
    """Request model for discovery search."""
    query: str = Field(..., description="Natural language query", min_length=3, max_length=1000)
    user_id: Optional[str] = Field(None, description="User ID for access control")


class DiscoveryResponse(BaseModel):
    """Response model for discovery results."""
    query: str
    results: Dict[str, Any]
    execution_time_ms: int
    timestamp: str


class KeywordSearchRequest(BaseModel):
    """Request for keyword-based search."""
    keyword: str = Field(..., description="Keyword to search for", min_length=2)
    domains: Optional[List[str]] = Field(None, description="Filter by data domains")
    limit: int = Field(20, ge=1, le=100)


@router.post("/search", response_model=DiscoveryResponse)
async def search_metadata(
    request: DiscoveryRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Search for relevant data sources using natural language.
    
    This endpoint uses an LLM to understand your question and find
    the most relevant Snowflake tables and columns.
    
    Examples:
    - "What was the supply chain lead time for ABC headphones in Q3?"
    - "Show me customer revenue data by region"
    - "Find inventory levels for wireless products"
    """
    try:
        result = await discovery_service.search(
            session=db,
            query=request.query,
            user_id=request.user_id
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/table/{schema_name}/{table_name}")
async def get_table_details(
    schema_name: str,
    table_name: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get detailed information about a specific table.
    
    Returns full metadata including columns, tags, and usage statistics.
    """
    result = await discovery_service.get_table_details(
        session=db,
        schema_name=schema_name.upper(),
        table_name=table_name.upper()
    )
    
    if not result:
        raise HTTPException(status_code=404, detail="Table not found")
    
    return result


@router.post("/keyword-search")
async def keyword_search(
    request: KeywordSearchRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Simple keyword-based search across table names and descriptions.
    
    Use this for quick lookups when you know part of the table name.
    """
    results = await discovery_service.keyword_search(
        session=db,
        keyword=request.keyword,
        user_domains=request.domains,
        limit=request.limit
    )
    
    return {
        "keyword": request.keyword,
        "count": len(results),
        "results": results
    }


@router.get("/suggestions")
async def get_suggestions(
    prefix: str = Query(..., min_length=2, description="Search prefix"),
    limit: int = Query(5, ge=1, le=20),
    db: AsyncSession = Depends(get_db)
):
    """
    Get autocomplete suggestions as user types.
    
    Returns matching table names for quick selection.
    """
    results = await discovery_service.keyword_search(
        session=db,
        keyword=prefix,
        limit=limit
    )
    
    suggestions = [
        {
            "value": f"{r['schema']}.{r['table']}",
            "label": r['table'],
            "description": r['description'][:100] if r['description'] else ""
        }
        for r in results
    ]
    
    return {"suggestions": suggestions}
