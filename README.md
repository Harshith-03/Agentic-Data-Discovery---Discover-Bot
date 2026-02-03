# Agentic Data Discovery Bot

An AI-powered data discovery bot that helps business users find the right Snowflake tables and columns using natural language queries.

## 🎯 Features

- **Natural Language Search**: Ask questions like "What was the supply chain lead time for ABC headphones in Q3?" and get relevant table recommendations
- **AI-Powered Discovery**: Uses Google Gemini LLM to understand user intent and map to metadata
- **Metadata Enrichment Agent**: Automatically scans and categorizes tables based on usage patterns
- **User Feedback Loop**: Thumbs up/down interface to improve recommendations
- **Access Control**: Respects data governance by filtering results based on user roles
- **Analytics Dashboard**: Track usage statistics and feedback metrics

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend (HTML/CSS/JS)                    │
│                   Data Discovery Interface                   │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                   FastAPI Backend                            │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │  Discovery  │  │  Feedback   │  │  Catalog/Enrichment │  │
│  │    API      │  │    API      │  │       API           │  │
│  └──────┬──────┘  └──────┬──────┘  └──────────┬──────────┘  │
│         │                │                     │             │
│  ┌──────▼──────────────────────────────────────▼──────────┐  │
│  │                   Service Layer                         │  │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────────┐ │  │
│  │  │   Gemini    │  │  Discovery  │  │   Enrichment    │ │  │
│  │  │   Service   │  │   Service   │  │     Agent       │ │  │
│  │  └─────────────┘  └─────────────┘  └─────────────────┘ │  │
│  └────────────────────────┬────────────────────────────────┘  │
│                           │                                   │
│  ┌────────────────────────▼────────────────────────────────┐  │
│  │              SQLite Database (Metadata Store)            │  │
│  │    Schemas │ Tables │ Columns │ Tags │ Query Logs       │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

## 📁 Project Structure

```
Agentic Data Discovery Bot/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application entry point
│   ├── config.py               # Configuration settings
│   ├── api/
│   │   ├── __init__.py
│   │   ├── health.py           # Health check endpoints
│   │   ├── discovery.py        # Discovery search endpoints
│   │   ├── feedback.py         # Feedback submission endpoints
│   │   └── catalog.py          # Catalog management endpoints
│   ├── database/
│   │   ├── __init__.py
│   │   ├── connection.py       # Database connection management
│   │   └── models.py           # SQLAlchemy models
│   ├── data/
│   │   ├── __init__.py
│   │   └── sample_metadata.py  # Sample Snowflake metadata
│   └── services/
│       ├── __init__.py
│       ├── gemini_service.py   # Gemini LLM integration
│       ├── discovery_service.py # Discovery orchestration
│       ├── feedback_service.py  # Feedback management
│       ├── enrichment_agent.py  # Metadata enrichment agent
│       └── metadata_loader.py   # Sample data loader
├── frontend/
│   ├── index.html              # Main HTML page
│   └── static/
│       ├── css/
│       │   └── styles.css      # Application styles
│       └── js/
│           └── app.js          # Frontend JavaScript
├── data/                       # SQLite database directory
├── .env                        # Environment variables
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## 🚀 Getting Started

### Prerequisites

- Python 3.10 or higher
- Google Gemini API key (get one at https://makersuite.google.com/app/apikey)

### Installation

1. **Navigate to the project directory:**
   ```bash
   cd "Agentic Data Discovery & Discover Bot"
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   
   # Windows
   .\venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables:**
   
   Edit the `.env` file and add your Gemini API key:
   ```
   GEMINI_API_KEY=your_actual_api_key_here
   ```

5. **Run the application:**
   ```bash
   python -m uvicorn app.main:app --reload --port 8000
   ```

6. **Open in browser:**
   
   Navigate to http://localhost:8000

## 📖 API Documentation

Once the application is running, access the interactive API documentation:

- **Swagger UI**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc

### Key Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/discovery/search` | POST | Natural language search for tables |
| `/api/discovery/table/{schema}/{table}` | GET | Get detailed table information |
| `/api/feedback/submit` | POST | Submit feedback on results |
| `/api/catalog/tables` | GET | List all tables with filters |
| `/api/catalog/enrich` | POST | Run metadata enrichment agent |
| `/api/catalog/stats` | GET | Get catalog statistics |

## 🎮 Usage Examples

### Natural Language Queries

Try these example queries in the search interface:

- "What was the supply chain lead time for ABC headphones in Q3?"
- "Show me inventory levels for wireless products"
- "Find customer revenue data by region"
- "What tables have product pricing information?"
- "Show me manufacturing defect rates"

### Access Control

Select different user profiles from the dropdown to see how access control works:

- **Finance Analyst**: Access to finance, sales, and product data
- **Supply Chain Analyst**: Access to supply chain and product data
- **Marketing Viewer**: Access to sales, customer, and product data
- **Admin**: Full access to all domains

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `GEMINI_API_KEY` | Google Gemini API key | Required |
| `APP_ENV` | Environment (development/production) | development |
| `APP_DEBUG` | Enable debug mode | true |
| `APP_PORT` | Application port | 8000 |

### Without Gemini API Key

The application works without a Gemini API key using a keyword-based mock response system. This is useful for testing and demonstration purposes.

## 📊 Sample Data

The application includes sample metadata for an audio company data warehouse:

### Schemas
- **FINANCE**: Revenue, budgets, accounts payable
- **SUPPLY_CHAIN**: Inventory, suppliers, manufacturing
- **SALES**: Orders, transactions
- **PRODUCT**: Product catalog, specifications
- **CUSTOMER**: Customer master data
- **HR**: Employee information

### Sample Tables
- `FINANCE.REVENUE_ACTUALS` - Revenue by product and period
- `SUPPLY_CHAIN.SUPPLIER_LEAD_TIMES` - Lead time metrics
- `SUPPLY_CHAIN.INVENTORY_LEVELS` - Current stock levels
- `SALES.ORDERS` - Customer orders
- `PRODUCT.PRODUCTS` - Product catalog
- And more...

## 🎯 Success Metrics

As defined in the PRD:

1. **Self-Service Adoption**: Target 30% reduction in discovery-related support tickets
2. **Catalog Coverage**: 95%+ of new objects automatically tagged within 24 hours

Track these metrics through:
- Query log analysis
- Feedback satisfaction rates
- Enrichment agent reports

## 🛠️ Development

### Running Tests
```bash
pytest
```

### Code Structure

- **Services**: Business logic layer with dependency injection
- **Models**: SQLAlchemy ORM models with relationships
- **APIs**: FastAPI routers with Pydantic validation
- **Frontend**: Vanilla JavaScript with modern CSS

## 📝 License

This project is for demonstration purposes.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request
