"""
Metadata Loader Service
Loads sample Snowflake metadata into the database.
"""

import json
from datetime import datetime, timedelta
import random
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connection import async_session
from app.database.models import Schema, Table, Column_, TableTag, User, QueryLog
from app.data.sample_metadata import SAMPLE_SCHEMAS, SAMPLE_TABLES, SAMPLE_USERS, SAMPLE_QUERY_LOGS
from loguru import logger


async def load_sample_data():
    """Load all sample data into the database."""
    async with async_session() as session:
        # Check if data already exists
        result = await session.execute(select(Schema).limit(1))
        if result.scalar_one_or_none():
            logger.info("Sample data already loaded, skipping...")
            return
        
        logger.info("Loading sample Snowflake metadata...")
        
        # Load schemas
        schema_map = {}
        for schema_data in SAMPLE_SCHEMAS:
            schema = Schema(
                name=schema_data["name"],
                database_name=schema_data["database_name"],
                description=schema_data["description"],
                owner=schema_data["owner"]
            )
            session.add(schema)
            await session.flush()
            schema_map[schema_data["name"]] = schema.id
        
        logger.info(f"Loaded {len(SAMPLE_SCHEMAS)} schemas")
        
        # Load tables and columns
        table_count = 0
        column_count = 0
        
        for table_data in SAMPLE_TABLES:
            schema_id = schema_map.get(table_data["schema"])
            if not schema_id:
                continue
            
            # Create table
            table = Table(
                name=table_data["name"],
                schema_id=schema_id,
                description=table_data["description"],
                table_type=table_data.get("table_type", "TABLE"),
                row_count=table_data.get("row_count"),
                data_domain=table_data.get("data_domain", "unknown"),
                priority=table_data.get("priority", "medium"),
                is_pii=table_data.get("is_pii", False),
                is_sensitive=table_data.get("is_sensitive", False),
                query_count=table_data.get("query_count", 0),
                last_queried_at=datetime.utcnow() - timedelta(days=random.randint(0, 30)),
                auto_tagged_at=datetime.utcnow()
            )
            session.add(table)
            await session.flush()
            table_count += 1
            
            # Create columns
            for col_data in table_data.get("columns", []):
                column = Column_(
                    name=col_data["name"],
                    table_id=table.id,
                    data_type=col_data["data_type"],
                    is_nullable=col_data.get("is_nullable", True),
                    is_primary_key=col_data.get("is_primary_key", False),
                    is_foreign_key=col_data.get("is_foreign_key", False),
                    description=col_data.get("description"),
                    is_pii=col_data.get("is_pii", False)
                )
                session.add(column)
                column_count += 1
            
            # Create tags
            for tag_name in table_data.get("tags", []):
                tag = TableTag(
                    table_id=table.id,
                    tag_name=tag_name,
                    auto_generated=True
                )
                session.add(tag)
        
        logger.info(f"Loaded {table_count} tables with {column_count} columns")
        
        # Load users
        for user_data in SAMPLE_USERS:
            user = User(
                username=user_data["username"],
                email=user_data["email"],
                role=user_data["role"],
                department=user_data["department"],
                allowed_domains=json.dumps(user_data["allowed_domains"])
            )
            session.add(user)
        
        logger.info(f"Loaded {len(SAMPLE_USERS)} sample users")
        
        # Load sample query logs
        for log_data in SAMPLE_QUERY_LOGS:
            query_log = QueryLog(
                natural_language_query=log_data["query"],
                matched_tables=json.dumps(log_data["tables"]),
                created_at=datetime.utcnow() - timedelta(days=random.randint(0, 60))
            )
            session.add(query_log)
        
        logger.info(f"Loaded {len(SAMPLE_QUERY_LOGS)} sample query logs")
        
        await session.commit()
        logger.info("Sample data loading completed!")
