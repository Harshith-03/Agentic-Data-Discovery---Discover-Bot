"""
Catalog API
Endpoints for metadata catalog management and enrichment.
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.database.connection import get_db
from app.database.models import Schema, Table, TableTag
from app.services.enrichment_agent import enrichment_agent

router = APIRouter()


class NewTableRequest(BaseModel):
    """Request model for adding new tables to catalog."""
    schema_name: str = Field(..., alias="schema")
    name: str
    database: str = "AUDIO_DW"
    description: Optional[str] = None
    domain: Optional[str] = None
    columns: Optional[List[Dict[str, str]]] = None
    
    class Config:
        populate_by_name = True


class EnrichmentResponse(BaseModel):
    """Response model for enrichment operations."""
    started_at: str
    completed_at: Optional[str] = None
    priority_updates: int
    auto_tags_added: int
    tables_processed: int
    errors: List[str]


@router.get("/schemas")
async def list_schemas(db: AsyncSession = Depends(get_db)):
    """
    List all available schemas in the catalog.
    """
    result = await db.execute(
        select(Schema).order_by(Schema.name)
    )
    schemas = result.scalars().all()
    
    return {
        "count": len(schemas),
        "schemas": [
            {
                "id": s.id,
                "name": s.name,
                "database": s.database_name,
                "description": s.description,
                "owner": s.owner
            }
            for s in schemas
        ]
    }


@router.get("/tables")
async def list_tables(
    schema_name: Optional[str] = None,
    domain: Optional[str] = None,
    priority: Optional[str] = None,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """
    List tables in the catalog with optional filters.
    
    - **schema_name**: Filter by schema
    - **domain**: Filter by data domain (finance, supply_chain, sales, etc.)
    - **priority**: Filter by priority (high, medium, low)
    """
    query = select(Table).join(Schema).options(selectinload(Table.tags))
    
    if schema_name:
        query = query.where(Schema.name == schema_name.upper())
    if domain:
        query = query.where(Table.data_domain == domain.lower())
    if priority:
        query = query.where(Table.priority == priority.lower())
    
    query = query.limit(limit)
    
    result = await db.execute(query)
    tables = result.scalars().all()
    
    table_list = []
    for t in tables:
        schema_result = await db.execute(select(Schema).where(Schema.id == t.schema_id))
        schema = schema_result.scalar_one()
        
        table_list.append({
            "id": t.id,
            "schema": schema.name,
            "name": t.name,
            "description": t.description,
            "domain": t.data_domain,
            "priority": t.priority,
            "row_count": t.row_count,
            "query_count": t.query_count,
            "is_pii": t.is_pii,
            "tags": [tag.tag_name for tag in t.tags]
        })
    
    return {
        "count": len(table_list),
        "tables": table_list
    }


@router.get("/stats")
async def get_catalog_stats(db: AsyncSession = Depends(get_db)):
    """
    Get statistics about the metadata catalog.
    
    Returns counts of schemas, tables, columns, and usage metrics.
    """
    return await enrichment_agent.get_catalog_stats(db)


@router.post("/enrich", response_model=EnrichmentResponse)
async def run_enrichment(db: AsyncSession = Depends(get_db)):
    """
    Run the metadata enrichment agent.
    
    This will:
    - Update table priorities based on query frequency
    - Generate auto-tags based on content analysis
    - Update usage statistics
    """
    result = await enrichment_agent.run_enrichment(db)
    return result


@router.post("/scan-new")
async def scan_new_tables(
    tables: List[NewTableRequest],
    db: AsyncSession = Depends(get_db)
):
    """
    Scan and catalog new Snowflake objects.
    
    Use this to add new tables to the catalog. The enrichment agent
    will automatically tag and categorize them.
    """
    table_defs = [
        {
            "schema": t.schema_name,
            "name": t.name,
            "database": t.database,
            "description": t.description,
            "domain": t.domain,
            "columns": t.columns or []
        }
        for t in tables
    ]
    
    result = await enrichment_agent.scan_new_objects(db, table_defs)
    return result


@router.get("/high-priority")
async def get_high_priority_tables(
    limit: int = 20,
    db: AsyncSession = Depends(get_db)
):
    """
    Get the most frequently used (high priority) tables.
    
    These are the tables that users query most often.
    """
    result = await db.execute(
        select(Table)
        .join(Schema)
        .where(Table.priority == "high")
        .order_by(Table.query_count.desc())
        .limit(limit)
    )
    tables = result.scalars().all()
    
    high_priority = []
    for t in tables:
        schema_result = await db.execute(select(Schema).where(Schema.id == t.schema_id))
        schema = schema_result.scalar_one()
        
        high_priority.append({
            "schema": schema.name,
            "table": t.name,
            "description": t.description,
            "domain": t.data_domain,
            "query_count": t.query_count,
            "last_queried": t.last_queried_at.isoformat() if t.last_queried_at else None
        })
    
    return {
        "count": len(high_priority),
        "tables": high_priority
    }


@router.get("/domains")
async def get_data_domains(db: AsyncSession = Depends(get_db)):
    """
    Get all available data domains and their table counts.
    """
    from sqlalchemy import func
    
    result = await db.execute(
        select(Table.data_domain, func.count(Table.id))
        .group_by(Table.data_domain)
    )
    domains = result.fetchall()
    
    return {
        "domains": [
            {"name": domain, "table_count": count}
            for domain, count in domains
        ]
    }
