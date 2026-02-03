"""
Metadata Enrichment Agent
Automatically scans, catalogs, and prioritizes tables based on usage patterns.
"""

import json
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from sqlalchemy import select, func, update
from sqlalchemy.ext.asyncio import AsyncSession
from loguru import logger

from app.database.models import Schema, Table, Column_, TableTag, QueryLog
from app.database.connection import async_session


class MetadataEnrichmentAgent:
    """
    Agent that automatically enriches metadata by:
    1. Analyzing query logs to identify high-priority tables
    2. Auto-tagging tables based on content and usage
    3. Keeping the data dictionary up to date
    """
    
    # Thresholds for priority classification
    HIGH_PRIORITY_THRESHOLD = 1000
    MEDIUM_PRIORITY_THRESHOLD = 500
    
    async def run_enrichment(self, session: AsyncSession) -> Dict[str, Any]:
        """
        Run the full metadata enrichment process.
        
        Returns:
            Summary of enrichment actions taken
        """
        logger.info("Starting metadata enrichment process...")
        
        results = {
            "started_at": datetime.utcnow().isoformat(),
            "priority_updates": 0,
            "auto_tags_added": 0,
            "tables_processed": 0,
            "errors": []
        }
        
        try:
            # Step 1: Analyze query logs and update priorities
            priority_updates = await self._update_table_priorities(session)
            results["priority_updates"] = priority_updates
            
            # Step 2: Generate auto-tags based on content analysis
            tags_added = await self._generate_auto_tags(session)
            results["auto_tags_added"] = tags_added
            
            # Step 3: Update table statistics
            tables_processed = await self._update_table_stats(session)
            results["tables_processed"] = tables_processed
            
            await session.commit()
            
        except Exception as e:
            logger.error(f"Enrichment error: {e}")
            results["errors"].append(str(e))
            await session.rollback()
        
        results["completed_at"] = datetime.utcnow().isoformat()
        logger.info(f"Enrichment completed: {results}")
        
        return results
    
    async def _update_table_priorities(self, session: AsyncSession) -> int:
        """
        Update table priorities based on query frequency.
        Tables with high query counts are marked as high priority.
        """
        updates = 0
        
        # Get all tables
        result = await session.execute(select(Table))
        tables = result.scalars().all()
        
        for table in tables:
            new_priority = self._calculate_priority(table.query_count)
            
            if table.priority != new_priority:
                table.priority = new_priority
                table.updated_at = datetime.utcnow()
                updates += 1
                logger.debug(f"Updated priority for {table.name}: {new_priority}")
        
        return updates
    
    def _calculate_priority(self, query_count: int) -> str:
        """Calculate priority based on query count."""
        if query_count >= self.HIGH_PRIORITY_THRESHOLD:
            return "high"
        elif query_count >= self.MEDIUM_PRIORITY_THRESHOLD:
            return "medium"
        else:
            return "low"
    
    async def _generate_auto_tags(self, session: AsyncSession) -> int:
        """
        Generate automatic tags for tables based on:
        - Column names and types
        - Table descriptions
        - Data patterns
        """
        tags_added = 0
        
        result = await session.execute(
            select(Table).options()
        )
        tables = result.scalars().all()
        
        for table in tables:
            # Get existing tags
            tag_result = await session.execute(
                select(TableTag.tag_name).where(TableTag.table_id == table.id)
            )
            existing_tags = set(row[0] for row in tag_result.fetchall())
            
            # Generate new tags
            new_tags = self._generate_tags_for_table(table)
            
            for tag in new_tags:
                if tag not in existing_tags:
                    new_tag = TableTag(
                        table_id=table.id,
                        tag_name=tag,
                        auto_generated=True
                    )
                    session.add(new_tag)
                    tags_added += 1
            
            # Update auto-tagged timestamp
            table.auto_tagged_at = datetime.utcnow()
        
        return tags_added
    
    def _generate_tags_for_table(self, table: Table) -> List[str]:
        """Generate tags based on table characteristics."""
        tags = []
        
        # Priority-based tags
        if table.priority == "high":
            tags.append("high-priority")
        
        # PII/Sensitivity tags
        if table.is_pii:
            tags.append("contains-pii")
        if table.is_sensitive:
            tags.append("sensitive-data")
        
        # Domain tags
        if table.data_domain:
            tags.append(f"domain-{table.data_domain}")
        
        # Size-based tags
        if table.row_count:
            if table.row_count > 1000000:
                tags.append("large-table")
            elif table.row_count > 100000:
                tags.append("medium-table")
            else:
                tags.append("small-table")
        
        # Usage-based tags
        if table.query_count > 1000:
            tags.append("frequently-queried")
        
        # Recency tags
        if table.last_queried_at:
            days_since_query = (datetime.utcnow() - table.last_queried_at).days
            if days_since_query <= 7:
                tags.append("recently-accessed")
            elif days_since_query > 90:
                tags.append("stale")
        
        return tags
    
    async def _update_table_stats(self, session: AsyncSession) -> int:
        """Update table statistics from query logs."""
        
        # Count queries per table from logs
        result = await session.execute(select(QueryLog))
        logs = result.scalars().all()
        
        table_query_counts: Dict[str, int] = {}
        
        for log in logs:
            if log.matched_tables:
                try:
                    tables = json.loads(log.matched_tables)
                    for table_name in tables:
                        table_query_counts[table_name] = table_query_counts.get(table_name, 0) + 1
                except json.JSONDecodeError:
                    pass
        
        # Update tables with new counts
        tables_updated = 0
        for table_name, count in table_query_counts.items():
            result = await session.execute(
                select(Table).where(Table.name == table_name)
            )
            table = result.scalar_one_or_none()
            
            if table:
                # Add to existing count
                table.query_count = (table.query_count or 0) + count
                table.last_queried_at = datetime.utcnow()
                tables_updated += 1
        
        return tables_updated
    
    async def get_catalog_stats(self, session: AsyncSession) -> Dict[str, Any]:
        """Get statistics about the metadata catalog."""
        
        # Count schemas
        schema_count = await session.execute(select(func.count(Schema.id)))
        
        # Count tables by domain
        domain_counts = await session.execute(
            select(Table.data_domain, func.count(Table.id))
            .group_by(Table.data_domain)
        )
        
        # Count tables by priority
        priority_counts = await session.execute(
            select(Table.priority, func.count(Table.id))
            .group_by(Table.priority)
        )
        
        # Count columns
        column_count = await session.execute(select(func.count(Column_.id)))
        
        # Count tags
        tag_count = await session.execute(select(func.count(TableTag.id)))
        
        # Get most queried tables
        top_tables = await session.execute(
            select(Table.name, Table.query_count)
            .order_by(Table.query_count.desc())
            .limit(10)
        )
        
        return {
            "total_schemas": schema_count.scalar_one(),
            "total_columns": column_count.scalar_one(),
            "total_tags": tag_count.scalar_one(),
            "tables_by_domain": dict(domain_counts.fetchall()),
            "tables_by_priority": dict(priority_counts.fetchall()),
            "top_queried_tables": [
                {"name": name, "query_count": count}
                for name, count in top_tables.fetchall()
            ],
            "last_enrichment": datetime.utcnow().isoformat()
        }
    
    async def scan_new_objects(
        self, 
        session: AsyncSession,
        new_tables: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Scan and catalog new Snowflake objects.
        This simulates the automatic cataloging of new tables.
        
        Args:
            new_tables: List of new table definitions to catalog
            
        Returns:
            Summary of cataloged objects
        """
        results = {
            "tables_added": 0,
            "columns_added": 0,
            "tags_added": 0,
            "errors": []
        }
        
        for table_def in new_tables:
            try:
                # Find or create schema
                schema_result = await session.execute(
                    select(Schema).where(Schema.name == table_def.get("schema", "DEFAULT"))
                )
                schema = schema_result.scalar_one_or_none()
                
                if not schema:
                    schema = Schema(
                        name=table_def.get("schema", "DEFAULT"),
                        database_name=table_def.get("database", "AUDIO_DW"),
                        description=f"Auto-created schema for {table_def.get('schema')}"
                    )
                    session.add(schema)
                    await session.flush()
                
                # Create table
                new_table = Table(
                    name=table_def["name"],
                    schema_id=schema.id,
                    description=table_def.get("description", "Auto-cataloged table"),
                    data_domain=table_def.get("domain", "unknown"),
                    priority="medium",
                    auto_tagged_at=datetime.utcnow()
                )
                session.add(new_table)
                await session.flush()
                results["tables_added"] += 1
                
                # Add columns
                for col_def in table_def.get("columns", []):
                    column = Column_(
                        name=col_def["name"],
                        table_id=new_table.id,
                        data_type=col_def.get("type", "VARCHAR"),
                        description=col_def.get("description", "")
                    )
                    session.add(column)
                    results["columns_added"] += 1
                
                # Auto-generate tags
                auto_tags = self._generate_tags_for_table(new_table)
                for tag in auto_tags:
                    tag_entry = TableTag(
                        table_id=new_table.id,
                        tag_name=tag,
                        auto_generated=True
                    )
                    session.add(tag_entry)
                    results["tags_added"] += 1
                
            except Exception as e:
                results["errors"].append(f"Error cataloging {table_def.get('name')}: {e}")
        
        await session.commit()
        return results


# Singleton instance
enrichment_agent = MetadataEnrichmentAgent()
