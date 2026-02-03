"""
Database Models for Agentic Data Discovery Bot
Defines SQLAlchemy models for metadata storage.
"""

from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, Float, ForeignKey, Enum
from sqlalchemy.orm import relationship, declarative_base
from datetime import datetime
import enum

Base = declarative_base()


class PriorityLevel(enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class DataDomain(enum.Enum):
    FINANCE = "finance"
    SUPPLY_CHAIN = "supply_chain"
    SALES = "sales"
    MARKETING = "marketing"
    HR = "hr"
    OPERATIONS = "operations"
    PRODUCT = "product"
    CUSTOMER = "customer"
    UNKNOWN = "unknown"


class Schema(Base):
    """Snowflake schema metadata."""
    __tablename__ = "schemas"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False, unique=True)
    database_name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    owner = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    tables = relationship("Table", back_populates="schema", cascade="all, delete-orphan")


class Table(Base):
    """Snowflake table metadata."""
    __tablename__ = "tables"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    schema_id = Column(Integer, ForeignKey("schemas.id"), nullable=False)
    description = Column(Text, nullable=True)
    table_type = Column(String(50), default="TABLE")  # TABLE, VIEW, MATERIALIZED_VIEW
    row_count = Column(Integer, nullable=True)
    size_bytes = Column(Integer, nullable=True)
    
    # Classification
    data_domain = Column(String(50), default="unknown")
    priority = Column(String(20), default="medium")
    is_pii = Column(Boolean, default=False)
    is_sensitive = Column(Boolean, default=False)
    
    # Access Control
    access_roles = Column(Text, nullable=True)  # JSON array of roles
    
    # Usage Statistics
    query_count = Column(Integer, default=0)
    last_queried_at = Column(DateTime, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    auto_tagged_at = Column(DateTime, nullable=True)
    
    # Relationships
    schema = relationship("Schema", back_populates="tables")
    columns = relationship("Column_", back_populates="table", cascade="all, delete-orphan")
    tags = relationship("TableTag", back_populates="table", cascade="all, delete-orphan")


class Column_(Base):
    """Snowflake column metadata."""
    __tablename__ = "columns"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    table_id = Column(Integer, ForeignKey("tables.id"), nullable=False)
    data_type = Column(String(100), nullable=False)
    is_nullable = Column(Boolean, default=True)
    is_primary_key = Column(Boolean, default=False)
    is_foreign_key = Column(Boolean, default=False)
    description = Column(Text, nullable=True)
    sample_values = Column(Text, nullable=True)  # JSON array of sample values
    is_pii = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    table = relationship("Table", back_populates="columns")


class TableTag(Base):
    """Tags associated with tables."""
    __tablename__ = "table_tags"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    table_id = Column(Integer, ForeignKey("tables.id"), nullable=False)
    tag_name = Column(String(100), nullable=False)
    tag_value = Column(String(255), nullable=True)
    auto_generated = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    table = relationship("Table", back_populates="tags")


class QueryLog(Base):
    """Log of queries for usage analysis."""
    __tablename__ = "query_logs"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String(255), nullable=True)
    natural_language_query = Column(Text, nullable=False)
    matched_tables = Column(Text, nullable=True)  # JSON array of table IDs
    response_text = Column(Text, nullable=True)
    execution_time_ms = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class Feedback(Base):
    """User feedback on discovery results."""
    __tablename__ = "feedback"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    query_log_id = Column(Integer, ForeignKey("query_logs.id"), nullable=True)
    user_id = Column(String(255), nullable=True)
    query_text = Column(Text, nullable=False)
    suggested_table_id = Column(Integer, ForeignKey("tables.id"), nullable=True)
    is_helpful = Column(Boolean, nullable=False)
    comment = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class User(Base):
    """User metadata for access control."""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(255), nullable=False, unique=True)
    email = Column(String(255), nullable=True)
    role = Column(String(100), default="viewer")  # admin, analyst, viewer
    department = Column(String(100), nullable=True)
    allowed_domains = Column(Text, nullable=True)  # JSON array of allowed data domains
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)
