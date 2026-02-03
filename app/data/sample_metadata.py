"""
Sample Snowflake Metadata for Audio Company
Contains realistic sample data for finance, supply chain, sales, and product domains.
"""

SAMPLE_SCHEMAS = [
    {
        "name": "FINANCE",
        "database_name": "AUDIO_DW",
        "description": "Financial data including revenue, costs, budgets, and accounting records",
        "owner": "FINANCE_TEAM"
    },
    {
        "name": "SUPPLY_CHAIN",
        "database_name": "AUDIO_DW",
        "description": "Supply chain operations including inventory, suppliers, logistics, and manufacturing",
        "owner": "OPERATIONS_TEAM"
    },
    {
        "name": "SALES",
        "database_name": "AUDIO_DW",
        "description": "Sales transactions, customer orders, and revenue tracking",
        "owner": "SALES_TEAM"
    },
    {
        "name": "PRODUCT",
        "database_name": "AUDIO_DW",
        "description": "Product catalog, specifications, and lifecycle management",
        "owner": "PRODUCT_TEAM"
    },
    {
        "name": "CUSTOMER",
        "database_name": "AUDIO_DW",
        "description": "Customer information, segments, and behavior analytics",
        "owner": "MARKETING_TEAM"
    },
    {
        "name": "HR",
        "database_name": "AUDIO_DW",
        "description": "Human resources data including employees and organizational structure",
        "owner": "HR_TEAM"
    }
]

SAMPLE_TABLES = [
    # FINANCE Schema Tables
    {
        "schema": "FINANCE",
        "name": "REVENUE_ACTUALS",
        "description": "Actual revenue figures by product line, region, and time period",
        "table_type": "TABLE",
        "row_count": 125000,
        "data_domain": "finance",
        "priority": "high",
        "query_count": 1250,
        "columns": [
            {"name": "REVENUE_ID", "data_type": "VARCHAR(36)", "is_primary_key": True, "description": "Unique identifier for revenue record"},
            {"name": "PRODUCT_ID", "data_type": "VARCHAR(36)", "is_foreign_key": True, "description": "Reference to product"},
            {"name": "REGION_CODE", "data_type": "VARCHAR(10)", "description": "Geographic region code"},
            {"name": "FISCAL_YEAR", "data_type": "INTEGER", "description": "Fiscal year"},
            {"name": "FISCAL_QUARTER", "data_type": "VARCHAR(2)", "description": "Fiscal quarter (Q1-Q4)"},
            {"name": "REVENUE_AMOUNT", "data_type": "DECIMAL(18,2)", "description": "Revenue amount in USD"},
            {"name": "UNITS_SOLD", "data_type": "INTEGER", "description": "Number of units sold"},
            {"name": "CREATED_AT", "data_type": "TIMESTAMP_NTZ", "description": "Record creation timestamp"}
        ],
        "tags": ["revenue", "actuals", "quarterly", "high-priority"]
    },
    {
        "schema": "FINANCE",
        "name": "COST_CENTER_BUDGET",
        "description": "Budget allocations by cost center and department",
        "table_type": "TABLE",
        "row_count": 850,
        "data_domain": "finance",
        "priority": "medium",
        "query_count": 320,
        "columns": [
            {"name": "BUDGET_ID", "data_type": "VARCHAR(36)", "is_primary_key": True, "description": "Unique budget identifier"},
            {"name": "COST_CENTER_ID", "data_type": "VARCHAR(20)", "description": "Cost center code"},
            {"name": "DEPARTMENT", "data_type": "VARCHAR(100)", "description": "Department name"},
            {"name": "FISCAL_YEAR", "data_type": "INTEGER", "description": "Fiscal year"},
            {"name": "BUDGET_AMOUNT", "data_type": "DECIMAL(18,2)", "description": "Allocated budget amount"},
            {"name": "SPENT_AMOUNT", "data_type": "DECIMAL(18,2)", "description": "Amount spent to date"},
            {"name": "REMAINING_AMOUNT", "data_type": "DECIMAL(18,2)", "description": "Remaining budget"}
        ],
        "tags": ["budget", "cost-center", "planning"]
    },
    {
        "schema": "FINANCE",
        "name": "ACCOUNTS_PAYABLE",
        "description": "Outstanding payments to vendors and suppliers",
        "table_type": "TABLE",
        "row_count": 45000,
        "data_domain": "finance",
        "priority": "high",
        "query_count": 890,
        "columns": [
            {"name": "AP_ID", "data_type": "VARCHAR(36)", "is_primary_key": True, "description": "Accounts payable record ID"},
            {"name": "VENDOR_ID", "data_type": "VARCHAR(36)", "is_foreign_key": True, "description": "Vendor reference"},
            {"name": "INVOICE_NUMBER", "data_type": "VARCHAR(50)", "description": "Vendor invoice number"},
            {"name": "INVOICE_DATE", "data_type": "DATE", "description": "Date of invoice"},
            {"name": "DUE_DATE", "data_type": "DATE", "description": "Payment due date"},
            {"name": "AMOUNT", "data_type": "DECIMAL(18,2)", "description": "Invoice amount"},
            {"name": "STATUS", "data_type": "VARCHAR(20)", "description": "Payment status (PENDING, PAID, OVERDUE)"},
            {"name": "PAYMENT_DATE", "data_type": "DATE", "is_nullable": True, "description": "Actual payment date"}
        ],
        "tags": ["payables", "vendor", "invoices"]
    },

    # SUPPLY_CHAIN Schema Tables
    {
        "schema": "SUPPLY_CHAIN",
        "name": "INVENTORY_LEVELS",
        "description": "Current inventory levels by product, warehouse, and location",
        "table_type": "TABLE",
        "row_count": 28500,
        "data_domain": "supply_chain",
        "priority": "high",
        "query_count": 2100,
        "columns": [
            {"name": "INVENTORY_ID", "data_type": "VARCHAR(36)", "is_primary_key": True, "description": "Inventory record ID"},
            {"name": "PRODUCT_ID", "data_type": "VARCHAR(36)", "is_foreign_key": True, "description": "Product reference"},
            {"name": "WAREHOUSE_ID", "data_type": "VARCHAR(20)", "description": "Warehouse location code"},
            {"name": "QUANTITY_ON_HAND", "data_type": "INTEGER", "description": "Current stock quantity"},
            {"name": "QUANTITY_RESERVED", "data_type": "INTEGER", "description": "Reserved for orders"},
            {"name": "QUANTITY_AVAILABLE", "data_type": "INTEGER", "description": "Available for sale"},
            {"name": "REORDER_POINT", "data_type": "INTEGER", "description": "Minimum stock threshold"},
            {"name": "LAST_UPDATED", "data_type": "TIMESTAMP_NTZ", "description": "Last update timestamp"}
        ],
        "tags": ["inventory", "stock", "warehouse", "high-priority"]
    },
    {
        "schema": "SUPPLY_CHAIN",
        "name": "SUPPLIER_LEAD_TIMES",
        "description": "Lead time metrics by supplier and product category",
        "table_type": "TABLE",
        "row_count": 3200,
        "data_domain": "supply_chain",
        "priority": "high",
        "query_count": 1450,
        "columns": [
            {"name": "LEAD_TIME_ID", "data_type": "VARCHAR(36)", "is_primary_key": True, "description": "Lead time record ID"},
            {"name": "SUPPLIER_ID", "data_type": "VARCHAR(36)", "is_foreign_key": True, "description": "Supplier reference"},
            {"name": "PRODUCT_CATEGORY", "data_type": "VARCHAR(50)", "description": "Product category (HEADPHONES, SPEAKERS, etc.)"},
            {"name": "PRODUCT_NAME", "data_type": "VARCHAR(200)", "description": "Specific product name"},
            {"name": "AVG_LEAD_TIME_DAYS", "data_type": "DECIMAL(5,1)", "description": "Average lead time in days"},
            {"name": "MIN_LEAD_TIME_DAYS", "data_type": "INTEGER", "description": "Minimum observed lead time"},
            {"name": "MAX_LEAD_TIME_DAYS", "data_type": "INTEGER", "description": "Maximum observed lead time"},
            {"name": "FISCAL_QUARTER", "data_type": "VARCHAR(7)", "description": "Fiscal quarter (e.g., 2024-Q3)"},
            {"name": "MEASUREMENT_DATE", "data_type": "DATE", "description": "Date of measurement"},
            {"name": "ON_TIME_DELIVERY_RATE", "data_type": "DECIMAL(5,2)", "description": "Percentage of on-time deliveries"}
        ],
        "tags": ["lead-time", "supplier", "delivery", "performance", "high-priority"]
    },
    {
        "schema": "SUPPLY_CHAIN",
        "name": "PURCHASE_ORDERS",
        "description": "Purchase orders to suppliers and vendors",
        "table_type": "TABLE",
        "row_count": 67000,
        "data_domain": "supply_chain",
        "priority": "medium",
        "query_count": 780,
        "columns": [
            {"name": "PO_ID", "data_type": "VARCHAR(36)", "is_primary_key": True, "description": "Purchase order ID"},
            {"name": "SUPPLIER_ID", "data_type": "VARCHAR(36)", "is_foreign_key": True, "description": "Supplier reference"},
            {"name": "ORDER_DATE", "data_type": "DATE", "description": "Order placement date"},
            {"name": "EXPECTED_DELIVERY", "data_type": "DATE", "description": "Expected delivery date"},
            {"name": "ACTUAL_DELIVERY", "data_type": "DATE", "is_nullable": True, "description": "Actual delivery date"},
            {"name": "TOTAL_AMOUNT", "data_type": "DECIMAL(18,2)", "description": "Total order value"},
            {"name": "STATUS", "data_type": "VARCHAR(20)", "description": "Order status"}
        ],
        "tags": ["purchase-orders", "procurement", "supplier"]
    },
    {
        "schema": "SUPPLY_CHAIN",
        "name": "MANUFACTURING_BATCHES",
        "description": "Manufacturing batch records and quality metrics",
        "table_type": "TABLE",
        "row_count": 12400,
        "data_domain": "supply_chain",
        "priority": "medium",
        "query_count": 420,
        "columns": [
            {"name": "BATCH_ID", "data_type": "VARCHAR(36)", "is_primary_key": True, "description": "Batch identifier"},
            {"name": "PRODUCT_ID", "data_type": "VARCHAR(36)", "is_foreign_key": True, "description": "Product reference"},
            {"name": "PRODUCTION_DATE", "data_type": "DATE", "description": "Production date"},
            {"name": "QUANTITY_PRODUCED", "data_type": "INTEGER", "description": "Units produced"},
            {"name": "DEFECT_RATE", "data_type": "DECIMAL(5,2)", "description": "Percentage of defects"},
            {"name": "FACILITY_ID", "data_type": "VARCHAR(20)", "description": "Manufacturing facility"}
        ],
        "tags": ["manufacturing", "production", "quality"]
    },

    # SALES Schema Tables
    {
        "schema": "SALES",
        "name": "ORDERS",
        "description": "Customer sales orders with line items and totals",
        "table_type": "TABLE",
        "row_count": 890000,
        "data_domain": "sales",
        "priority": "high",
        "query_count": 3200,
        "columns": [
            {"name": "ORDER_ID", "data_type": "VARCHAR(36)", "is_primary_key": True, "description": "Order identifier"},
            {"name": "CUSTOMER_ID", "data_type": "VARCHAR(36)", "is_foreign_key": True, "description": "Customer reference"},
            {"name": "ORDER_DATE", "data_type": "TIMESTAMP_NTZ", "description": "Order placement timestamp"},
            {"name": "SHIP_DATE", "data_type": "DATE", "is_nullable": True, "description": "Shipment date"},
            {"name": "TOTAL_AMOUNT", "data_type": "DECIMAL(18,2)", "description": "Order total"},
            {"name": "DISCOUNT_AMOUNT", "data_type": "DECIMAL(18,2)", "description": "Applied discounts"},
            {"name": "TAX_AMOUNT", "data_type": "DECIMAL(18,2)", "description": "Tax amount"},
            {"name": "STATUS", "data_type": "VARCHAR(20)", "description": "Order status"},
            {"name": "CHANNEL", "data_type": "VARCHAR(50)", "description": "Sales channel (ONLINE, RETAIL, WHOLESALE)"}
        ],
        "tags": ["orders", "sales", "revenue", "high-priority"]
    },
    {
        "schema": "SALES",
        "name": "ORDER_ITEMS",
        "description": "Individual line items within customer orders",
        "table_type": "TABLE",
        "row_count": 2450000,
        "data_domain": "sales",
        "priority": "medium",
        "query_count": 1800,
        "columns": [
            {"name": "ITEM_ID", "data_type": "VARCHAR(36)", "is_primary_key": True, "description": "Line item ID"},
            {"name": "ORDER_ID", "data_type": "VARCHAR(36)", "is_foreign_key": True, "description": "Parent order reference"},
            {"name": "PRODUCT_ID", "data_type": "VARCHAR(36)", "is_foreign_key": True, "description": "Product reference"},
            {"name": "QUANTITY", "data_type": "INTEGER", "description": "Quantity ordered"},
            {"name": "UNIT_PRICE", "data_type": "DECIMAL(10,2)", "description": "Price per unit"},
            {"name": "LINE_TOTAL", "data_type": "DECIMAL(18,2)", "description": "Line item total"}
        ],
        "tags": ["order-items", "line-items", "sales"]
    },

    # PRODUCT Schema Tables
    {
        "schema": "PRODUCT",
        "name": "PRODUCTS",
        "description": "Master product catalog with specifications and pricing",
        "table_type": "TABLE",
        "row_count": 1250,
        "data_domain": "product",
        "priority": "high",
        "query_count": 4500,
        "columns": [
            {"name": "PRODUCT_ID", "data_type": "VARCHAR(36)", "is_primary_key": True, "description": "Product identifier"},
            {"name": "SKU", "data_type": "VARCHAR(50)", "description": "Stock keeping unit"},
            {"name": "PRODUCT_NAME", "data_type": "VARCHAR(200)", "description": "Product display name"},
            {"name": "CATEGORY", "data_type": "VARCHAR(50)", "description": "Product category"},
            {"name": "SUBCATEGORY", "data_type": "VARCHAR(50)", "description": "Product subcategory"},
            {"name": "BRAND", "data_type": "VARCHAR(100)", "description": "Brand name"},
            {"name": "LIST_PRICE", "data_type": "DECIMAL(10,2)", "description": "List price"},
            {"name": "COST", "data_type": "DECIMAL(10,2)", "description": "Unit cost", "is_sensitive": True},
            {"name": "LAUNCH_DATE", "data_type": "DATE", "description": "Product launch date"},
            {"name": "STATUS", "data_type": "VARCHAR(20)", "description": "Product status (ACTIVE, DISCONTINUED)"},
            {"name": "DESCRIPTION", "data_type": "TEXT", "description": "Product description"}
        ],
        "tags": ["products", "catalog", "master-data", "high-priority"]
    },
    {
        "schema": "PRODUCT",
        "name": "PRODUCT_SPECIFICATIONS",
        "description": "Technical specifications for audio products",
        "table_type": "TABLE",
        "row_count": 1250,
        "data_domain": "product",
        "priority": "medium",
        "query_count": 650,
        "columns": [
            {"name": "SPEC_ID", "data_type": "VARCHAR(36)", "is_primary_key": True, "description": "Specification ID"},
            {"name": "PRODUCT_ID", "data_type": "VARCHAR(36)", "is_foreign_key": True, "description": "Product reference"},
            {"name": "DRIVER_SIZE", "data_type": "VARCHAR(20)", "description": "Speaker driver size"},
            {"name": "FREQUENCY_RESPONSE", "data_type": "VARCHAR(50)", "description": "Frequency response range"},
            {"name": "IMPEDANCE", "data_type": "INTEGER", "description": "Impedance in ohms"},
            {"name": "SENSITIVITY", "data_type": "DECIMAL(5,1)", "description": "Sensitivity in dB"},
            {"name": "WIRELESS", "data_type": "BOOLEAN", "description": "Wireless capability"},
            {"name": "BATTERY_LIFE_HOURS", "data_type": "INTEGER", "is_nullable": True, "description": "Battery life for wireless"},
            {"name": "NOISE_CANCELLING", "data_type": "BOOLEAN", "description": "Active noise cancelling feature"}
        ],
        "tags": ["specifications", "technical", "audio"]
    },

    # CUSTOMER Schema Tables
    {
        "schema": "CUSTOMER",
        "name": "CUSTOMERS",
        "description": "Customer master data with contact and segment information",
        "table_type": "TABLE",
        "row_count": 450000,
        "data_domain": "customer",
        "priority": "high",
        "is_pii": True,
        "query_count": 2800,
        "columns": [
            {"name": "CUSTOMER_ID", "data_type": "VARCHAR(36)", "is_primary_key": True, "description": "Customer identifier"},
            {"name": "EMAIL", "data_type": "VARCHAR(255)", "description": "Customer email", "is_pii": True},
            {"name": "FIRST_NAME", "data_type": "VARCHAR(100)", "description": "First name", "is_pii": True},
            {"name": "LAST_NAME", "data_type": "VARCHAR(100)", "description": "Last name", "is_pii": True},
            {"name": "SEGMENT", "data_type": "VARCHAR(50)", "description": "Customer segment (PREMIUM, STANDARD, BASIC)"},
            {"name": "LIFETIME_VALUE", "data_type": "DECIMAL(18,2)", "description": "Customer lifetime value"},
            {"name": "SIGNUP_DATE", "data_type": "DATE", "description": "Account creation date"},
            {"name": "COUNTRY", "data_type": "VARCHAR(100)", "description": "Customer country"},
            {"name": "REGION", "data_type": "VARCHAR(50)", "description": "Geographic region"}
        ],
        "tags": ["customers", "master-data", "pii", "high-priority"]
    },

    # HR Schema Tables
    {
        "schema": "HR",
        "name": "EMPLOYEES",
        "description": "Employee information and organizational structure",
        "table_type": "TABLE",
        "row_count": 2500,
        "data_domain": "hr",
        "priority": "low",
        "is_pii": True,
        "is_sensitive": True,
        "query_count": 180,
        "columns": [
            {"name": "EMPLOYEE_ID", "data_type": "VARCHAR(36)", "is_primary_key": True, "description": "Employee identifier"},
            {"name": "EMAIL", "data_type": "VARCHAR(255)", "description": "Work email", "is_pii": True},
            {"name": "FIRST_NAME", "data_type": "VARCHAR(100)", "description": "First name", "is_pii": True},
            {"name": "LAST_NAME", "data_type": "VARCHAR(100)", "description": "Last name", "is_pii": True},
            {"name": "DEPARTMENT", "data_type": "VARCHAR(100)", "description": "Department name"},
            {"name": "TITLE", "data_type": "VARCHAR(200)", "description": "Job title"},
            {"name": "HIRE_DATE", "data_type": "DATE", "description": "Date of hire"},
            {"name": "MANAGER_ID", "data_type": "VARCHAR(36)", "is_foreign_key": True, "description": "Manager reference", "is_nullable": True},
            {"name": "SALARY", "data_type": "DECIMAL(18,2)", "description": "Annual salary", "is_pii": True, "is_sensitive": True}
        ],
        "tags": ["employees", "hr", "pii", "sensitive"]
    }
]

# Sample users with different access levels
SAMPLE_USERS = [
    {
        "username": "analyst_finance",
        "email": "finance.analyst@audiocompany.com",
        "role": "analyst",
        "department": "Finance",
        "allowed_domains": ["finance", "sales", "product"]
    },
    {
        "username": "analyst_supply",
        "email": "supply.analyst@audiocompany.com",
        "role": "analyst",
        "department": "Operations",
        "allowed_domains": ["supply_chain", "product"]
    },
    {
        "username": "admin_user",
        "email": "admin@audiocompany.com",
        "role": "admin",
        "department": "IT",
        "allowed_domains": ["finance", "supply_chain", "sales", "product", "customer", "hr"]
    },
    {
        "username": "viewer_marketing",
        "email": "marketing.viewer@audiocompany.com",
        "role": "viewer",
        "department": "Marketing",
        "allowed_domains": ["sales", "customer", "product"]
    }
]

# Sample query logs for usage analysis
SAMPLE_QUERY_LOGS = [
    {"query": "What was the revenue for headphones in Q3 2024?", "tables": ["REVENUE_ACTUALS", "PRODUCTS"]},
    {"query": "Show me the supply chain lead time for ABC headphones", "tables": ["SUPPLIER_LEAD_TIMES", "PRODUCTS"]},
    {"query": "How much inventory do we have for wireless earbuds?", "tables": ["INVENTORY_LEVELS", "PRODUCTS"]},
    {"query": "What are the top selling products this quarter?", "tables": ["ORDERS", "ORDER_ITEMS", "PRODUCTS"]},
    {"query": "Find customer data for premium segment", "tables": ["CUSTOMERS"]},
    {"query": "Show budget vs actuals for engineering department", "tables": ["COST_CENTER_BUDGET"]},
    {"query": "What is the defect rate in manufacturing?", "tables": ["MANUFACTURING_BATCHES"]},
    {"query": "Accounts payable status for this month", "tables": ["ACCOUNTS_PAYABLE"]},
    {"query": "Lead time trends for Q3", "tables": ["SUPPLIER_LEAD_TIMES"]},
    {"query": "Product specifications for noise cancelling headphones", "tables": ["PRODUCTS", "PRODUCT_SPECIFICATIONS"]}
]
