"""
Gemini LLM Service
Provides integration with Google's Gemini API for natural language processing.
"""

import google.generativeai as genai
from typing import Optional, List, Dict, Any
import json
from loguru import logger

from app.config import settings


class GeminiService:
    """Service for interacting with Google Gemini API."""
    
    def __init__(self):
        """Initialize the Gemini service."""
        self.model = None
        self._initialized = False
        
    def initialize(self):
        """Configure and initialize the Gemini model."""
        if self._initialized:
            return
            
        if not settings.gemini_api_key or settings.gemini_api_key == "your_gemini_api_key_here":
            logger.warning("Gemini API key not configured. Using mock responses.")
            return
            
        try:
            genai.configure(api_key=settings.gemini_api_key)
            self.model = genai.GenerativeModel(settings.gemini_model)
            self._initialized = True
            logger.info("Gemini service initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Gemini service: {e}")
    
    async def analyze_query(
        self, 
        user_query: str, 
        metadata_context: str,
        user_domains: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Analyze a natural language query and map it to relevant tables/columns.
        
        Args:
            user_query: The user's natural language question
            metadata_context: JSON string of available metadata
            user_domains: List of data domains the user can access
            
        Returns:
            Dictionary with matched tables, columns, and explanation
        """
        self.initialize()
        
        # If not initialized, use mock response
        if not self._initialized:
            return self._mock_analyze_query(user_query, metadata_context, user_domains)
        
        prompt = self._build_discovery_prompt(user_query, metadata_context, user_domains)
        
        try:
            response = await self.model.generate_content_async(
                prompt,
                generation_config=genai.GenerationConfig(
                    temperature=settings.temperature,
                    max_output_tokens=settings.max_tokens,
                )
            )
            
            return self._parse_response(response.text)
            
        except Exception as e:
            logger.error(f"Error calling Gemini API: {e}")
            return {
                "error": str(e),
                "matched_tables": [],
                "explanation": "An error occurred while processing your query."
            }
    
    def _build_discovery_prompt(
        self, 
        user_query: str, 
        metadata_context: str,
        user_domains: Optional[List[str]] = None
    ) -> str:
        """Build the prompt for data discovery."""
        
        domain_filter = ""
        if user_domains:
            domain_filter = f"\nThe user only has access to these data domains: {', '.join(user_domains)}. Only suggest tables from these domains."
        
        prompt = f"""You are an intelligent data discovery assistant for an audio company's Snowflake data warehouse. 
Your job is to help business users find the right tables and columns for their data needs.

## Available Metadata:
{metadata_context}
{domain_filter}

## User Query:
"{user_query}"

## Instructions:
1. Analyze the user's query to understand what data they're looking for
2. Match their request to the most relevant tables and columns from the metadata
3. Consider the data domain (finance, supply_chain, sales, product, customer, hr)
4. Prioritize high-priority tables when relevant
5. Explain why each table/column is relevant

## Response Format (JSON):
{{
    "matched_tables": [
        {{
            "schema": "SCHEMA_NAME",
            "table": "TABLE_NAME",
            "relevance_score": 0.95,
            "reason": "Why this table matches the query",
            "relevant_columns": [
                {{
                    "name": "COLUMN_NAME",
                    "description": "Column description",
                    "usage": "How to use this column for the query"
                }}
            ]
        }}
    ],
    "suggested_query_approach": "A brief explanation of how to approach the data analysis",
    "additional_context": "Any helpful context about the data or common patterns",
    "confidence": "high|medium|low"
}}

Respond with only valid JSON, no markdown formatting."""
        
        return prompt
    
    def _parse_response(self, response_text: str) -> Dict[str, Any]:
        """Parse the Gemini response into structured data."""
        try:
            # Clean up response if needed
            cleaned = response_text.strip()
            if cleaned.startswith("```json"):
                cleaned = cleaned[7:]
            if cleaned.startswith("```"):
                cleaned = cleaned[3:]
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3]
            
            return json.loads(cleaned.strip())
        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse Gemini response as JSON: {e}")
            return {
                "matched_tables": [],
                "explanation": response_text,
                "error": "Response was not valid JSON"
            }
    
    def _mock_analyze_query(
        self, 
        user_query: str, 
        metadata_context: str,
        user_domains: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Provide mock responses when Gemini is not configured.
        Uses keyword matching for demonstration.
        """
        query_lower = user_query.lower()
        matched_tables = []
        
        # Keywords to table mapping
        keyword_mappings = {
            ("lead time", "supply chain", "supplier", "delivery"): {
                "schema": "SUPPLY_CHAIN",
                "table": "SUPPLIER_LEAD_TIMES",
                "reason": "Contains supplier lead time metrics by product and quarter",
                "columns": ["AVG_LEAD_TIME_DAYS", "PRODUCT_NAME", "FISCAL_QUARTER", "ON_TIME_DELIVERY_RATE"]
            },
            ("inventory", "stock", "warehouse"): {
                "schema": "SUPPLY_CHAIN",
                "table": "INVENTORY_LEVELS",
                "reason": "Contains current inventory levels by product and warehouse",
                "columns": ["QUANTITY_ON_HAND", "QUANTITY_AVAILABLE", "PRODUCT_ID", "WAREHOUSE_ID"]
            },
            ("revenue", "sales amount", "income"): {
                "schema": "FINANCE",
                "table": "REVENUE_ACTUALS",
                "reason": "Contains actual revenue figures by product and period",
                "columns": ["REVENUE_AMOUNT", "FISCAL_QUARTER", "PRODUCT_ID", "UNITS_SOLD"]
            },
            ("order", "purchase", "transaction"): {
                "schema": "SALES",
                "table": "ORDERS",
                "reason": "Contains customer order data",
                "columns": ["ORDER_ID", "TOTAL_AMOUNT", "ORDER_DATE", "STATUS"]
            },
            ("product", "headphone", "speaker", "earbud"): {
                "schema": "PRODUCT",
                "table": "PRODUCTS",
                "reason": "Master product catalog with specifications",
                "columns": ["PRODUCT_NAME", "CATEGORY", "SKU", "LIST_PRICE"]
            },
            ("customer", "client", "buyer"): {
                "schema": "CUSTOMER",
                "table": "CUSTOMERS",
                "reason": "Customer master data",
                "columns": ["CUSTOMER_ID", "SEGMENT", "LIFETIME_VALUE", "REGION"]
            },
            ("budget", "cost center", "expense"): {
                "schema": "FINANCE",
                "table": "COST_CENTER_BUDGET",
                "reason": "Budget allocations by department",
                "columns": ["BUDGET_AMOUNT", "SPENT_AMOUNT", "DEPARTMENT", "FISCAL_YEAR"]
            },
            ("manufacturing", "production", "defect"): {
                "schema": "SUPPLY_CHAIN",
                "table": "MANUFACTURING_BATCHES",
                "reason": "Manufacturing batch records and quality metrics",
                "columns": ["DEFECT_RATE", "QUANTITY_PRODUCED", "PRODUCTION_DATE"]
            }
        }
        
        # Find matching tables based on keywords
        for keywords, table_info in keyword_mappings.items():
            if any(kw in query_lower for kw in keywords):
                # Check domain access
                if user_domains:
                    domain = table_info["schema"].lower()
                    if domain not in [d.lower() for d in user_domains]:
                        continue
                
                matched_tables.append({
                    "schema": table_info["schema"],
                    "table": table_info["table"],
                    "relevance_score": 0.85,
                    "reason": table_info["reason"],
                    "relevant_columns": [
                        {"name": col, "description": "", "usage": "Relevant for your query"}
                        for col in table_info["columns"]
                    ]
                })
        
        # If nothing matched, suggest the product table as default
        if not matched_tables:
            matched_tables.append({
                "schema": "PRODUCT",
                "table": "PRODUCTS",
                "relevance_score": 0.5,
                "reason": "General product information might be relevant",
                "relevant_columns": [
                    {"name": "PRODUCT_NAME", "description": "Product name", "usage": "Identify products"}
                ]
            })
        
        return {
            "matched_tables": matched_tables[:5],  # Limit to top 5
            "suggested_query_approach": "Start by exploring the suggested tables and join them as needed.",
            "additional_context": "This is a demo response. Configure your Gemini API key for full functionality.",
            "confidence": "medium" if matched_tables else "low"
        }


# Singleton instance
gemini_service = GeminiService()
