"""
Discovery Service
Orchestrates the data discovery process using LLM and metadata.
"""

import json
from typing import Optional, List, Dict, Any
from datetime import datetime
from sqlalchemy import select, or_, func
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from loguru import logger

from app.database.models import Schema, Table, Column_, TableTag, User, QueryLog
from app.services.gemini_service import gemini_service


class DiscoveryService:
    """Service for handling data discovery requests."""
    
    async def search(
        self,
        session: AsyncSession,
        query: str,
        user_id: Optional[str] = None,
        limit: int = 10
    ) -> Dict[str, Any]:
        """
        Search for relevant tables based on natural language query.
        
        Args:
            session: Database session
            query: Natural language query from user
            user_id: Optional user ID for access control
            limit: Maximum number of results
            
        Returns:
            Discovery results with matched tables and metadata
        """
        start_time = datetime.utcnow()
        
        # Get user's allowed domains if user_id provided
        user_domains = None
        if user_id:
            user_domains = await self._get_user_domains(session, user_id)
        
        # Build metadata context for LLM
        metadata_context = await self._build_metadata_context(session, user_domains)
        
        # Call LLM for analysis
        llm_result = await gemini_service.analyze_query(
            user_query=query,
            metadata_context=metadata_context,
            user_domains=user_domains
        )
        
        # Enrich results with full metadata
        enriched_results = await self._enrich_results(session, llm_result)
        
        # Log the query
        execution_time = int((datetime.utcnow() - start_time).total_seconds() * 1000)
        await self._log_query(session, query, enriched_results, execution_time)
        
        return {
            "query": query,
            "results": enriched_results,
            "execution_time_ms": execution_time,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    async def get_table_details(
        self,
        session: AsyncSession,
        schema_name: str,
        table_name: str
    ) -> Optional[Dict[str, Any]]:
        """Get detailed information about a specific table."""
        
        result = await session.execute(
            select(Table)
            .join(Schema)
            .options(selectinload(Table.columns), selectinload(Table.tags))
            .where(Schema.name == schema_name, Table.name == table_name)
        )
        table = result.scalar_one_or_none()
        
        if not table:
            return None
        
        schema_result = await session.execute(
            select(Schema).where(Schema.id == table.schema_id)
        )
        schema = schema_result.scalar_one()
        
        return {
            "schema": schema.name,
            "database": schema.database_name,
            "table": table.name,
            "description": table.description,
            "type": table.table_type,
            "row_count": table.row_count,
            "data_domain": table.data_domain,
            "priority": table.priority,
            "is_pii": table.is_pii,
            "is_sensitive": table.is_sensitive,
            "query_count": table.query_count,
            "last_queried": table.last_queried_at.isoformat() if table.last_queried_at else None,
            "columns": [
                {
                    "name": col.name,
                    "data_type": col.data_type,
                    "nullable": col.is_nullable,
                    "primary_key": col.is_primary_key,
                    "foreign_key": col.is_foreign_key,
                    "description": col.description,
                    "is_pii": col.is_pii
                }
                for col in table.columns
            ],
            "tags": [tag.tag_name for tag in table.tags]
        }
    
    async def keyword_search(
        self,
        session: AsyncSession,
        keyword: str,
        user_domains: Optional[List[str]] = None,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """Simple keyword-based search across tables and columns."""
        
        search_term = f"%{keyword.lower()}%"
        
        # Build query with optional domain filter
        query = (
            select(Table)
            .join(Schema)
            .options(selectinload(Table.columns), selectinload(Table.tags))
            .where(
                or_(
                    func.lower(Table.name).like(search_term),
                    func.lower(Table.description).like(search_term)
                )
            )
        )
        
        if user_domains:
            query = query.where(Table.data_domain.in_([d.lower() for d in user_domains]))
        
        result = await session.execute(query.limit(limit))
        tables = result.scalars().all()
        
        results = []
        for table in tables:
            schema_result = await session.execute(
                select(Schema).where(Schema.id == table.schema_id)
            )
            schema = schema_result.scalar_one()
            
            results.append({
                "schema": schema.name,
                "table": table.name,
                "description": table.description,
                "data_domain": table.data_domain,
                "priority": table.priority,
                "column_count": len(table.columns),
                "tags": [tag.tag_name for tag in table.tags]
            })
        
        return results
    
    async def _get_user_domains(
        self, 
        session: AsyncSession, 
        user_id: str
    ) -> Optional[List[str]]:
        """Get the data domains a user is allowed to access."""
        result = await session.execute(
            select(User).where(User.username == user_id)
        )
        user = result.scalar_one_or_none()
        
        if user and user.allowed_domains:
            try:
                return json.loads(user.allowed_domains)
            except json.JSONDecodeError:
                pass
        
        # Default: allow all domains if user not found or no restrictions
        return None
    
    async def _build_metadata_context(
        self,
        session: AsyncSession,
        user_domains: Optional[List[str]] = None
    ) -> str:
        """Build a metadata context string for the LLM."""
        
        query = (
            select(Table)
            .join(Schema)
            .options(selectinload(Table.columns), selectinload(Table.tags))
        )
        
        if user_domains:
            query = query.where(Table.data_domain.in_([d.lower() for d in user_domains]))
        
        result = await session.execute(query)
        tables = result.scalars().all()
        
        metadata = []
        for table in tables:
            schema_result = await session.execute(
                select(Schema).where(Schema.id == table.schema_id)
            )
            schema = schema_result.scalar_one()
            
            table_info = {
                "schema": schema.name,
                "table": table.name,
                "description": table.description,
                "domain": table.data_domain,
                "priority": table.priority,
                "row_count": table.row_count,
                "columns": [
                    {
                        "name": col.name,
                        "type": col.data_type,
                        "description": col.description
                    }
                    for col in table.columns
                ],
                "tags": [tag.tag_name for tag in table.tags]
            }
            metadata.append(table_info)
        
        return json.dumps(metadata, indent=2)
    
    async def _enrich_results(
        self,
        session: AsyncSession,
        llm_result: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Enrich LLM results with additional metadata."""
        
        matched_tables = llm_result.get("matched_tables", [])
        enriched_tables = []
        
        for match in matched_tables:
            schema_name = match.get("schema")
            table_name = match.get("table")
            
            if schema_name and table_name:
                table_details = await self.get_table_details(session, schema_name, table_name)
                if table_details:
                    enriched_tables.append({
                        **match,
                        "full_details": table_details
                    })
                else:
                    enriched_tables.append(match)
            else:
                enriched_tables.append(match)
        
        return {
            "matched_tables": enriched_tables,
            "suggested_approach": llm_result.get("suggested_query_approach", ""),
            "context": llm_result.get("additional_context", ""),
            "confidence": llm_result.get("confidence", "medium")
        }
    
    async def _log_query(
        self,
        session: AsyncSession,
        query: str,
        results: Dict[str, Any],
        execution_time: int
    ):
        """Log the query for analytics and improvement."""
        try:
            matched_tables = [
                t.get("table", "") 
                for t in results.get("matched_tables", [])
            ]
            
            log_entry = QueryLog(
                natural_language_query=query,
                matched_tables=json.dumps(matched_tables),
                execution_time_ms=execution_time
            )
            session.add(log_entry)
            await session.flush()
        except Exception as e:
            logger.warning(f"Failed to log query: {e}")


# Singleton instance
discovery_service = DiscoveryService()
