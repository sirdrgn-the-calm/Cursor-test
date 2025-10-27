# Background Agent - Project Overview

## 🎯 Project Goal

A comprehensive, intelligent web scraping system that can extract product information from **any website** using multiple strategies, regardless of whether the website provides webhooks or APIs.

## 🏗️ Architecture

### Core Components

#### 1. **Smart Detection System** (`scrapers/`)
- **Webhook Detector** (`webhook_detector.py`): 
  - Automatically detects public APIs and webhooks
  - Searches for REST APIs, GraphQL endpoints
  - Finds API references in page source
  - Validates and fetches product data from APIs

- **Sitemap Parser** (`sitemap_parser.py`):
  - Discovers sitemaps through robots.txt
  - Parses sitemap XML files
  - Extracts product URLs using pattern matching
  - Handles sitemap indexes recursively

- **Intelligent Scraper** (`intelligent_scraper.py`):
  - Multiple extraction strategies:
    1. JSON-LD structured data (Schema.org)
    2. Open Graph and meta tags
    3. Common HTML patterns and selectors
    4. Content extraction
  - Extracts comprehensive product information:
    - Name, price, sale price, discount
    - Description, specifications, features
    - Images, videos
    - Brand, SKU, category
    - Stock status, ratings, reviews

#### 2. **Database Layer** (`models/`, `database.py`)
- **Product Model**: Stores all product information with rich metadata
- **Scraping Job Model**: Tracks scraping sessions, status, errors
- SQLAlchemy ORM with SQLite (easily switchable to PostgreSQL/MySQL)
- Automatic timestamp tracking
- Relationship management

#### 3. **Export System** (`exporters/`)
Supports multiple export formats:
- **Excel** (`excel_exporter.py`): 
  - Formatted XLSX with styling
  - Auto-sized columns
  - Flattened specifications
  
- **CSV** (`csv_exporter.py`):
  - UTF-8 with BOM
  - Compatible with Excel and Google Sheets
  
- **Notion** (`notion_exporter.py`):
  - Direct integration with Notion API
  - Automatic database creation
  - Property mapping
  
- **Airtable** (`airtable_exporter.py`):
  - Batch creation (10 records at a time)
  - Field type conversion
  
- **Google Sheets** (`sheets_exporter.py`):
  - Service account authentication
  - Formatted headers
  - Direct web link

#### 4. **FastAPI Backend** (`main.py`)
RESTful API with endpoints:
- `POST /api/scrape`: Start scraping job
- `GET /api/jobs`: List all jobs
- `GET /api/jobs/{id}`: Get job details
- `GET /api/products`: List products (with filters)
- `POST /api/export`: Export products
- `DELETE /api/jobs/{id}`: Delete job
- `DELETE /api/products/{id}`: Delete product

Background task processing for non-blocking scraping.

#### 5. **Web UI** (`static/`)
Modern, responsive interface:
- **index.html**: Main application page
- **style.css**: Beautiful gradient design, animations
- **app.js**: Dynamic content loading, real-time updates
- Auto-refresh for running jobs
- Modal dialogs for export configuration
- Notification system

#### 6. **Utilities** (`utils/`)
Helper functions:
- Domain extraction
- URL validation
- Text cleaning and normalization
- Price parsing (multiple formats, currencies)
- Structured data extraction
- Currency detection

## 🔄 Scraping Flow

```
1. User enters URL
   ↓
2. Create scraping job (status: pending)
   ↓
3. Background task starts (status: running)
   ↓
4. Strategy Selection:
   - Try API detection first ⚡
   - Fall back to sitemap parsing 🗺️
   - Finally try single page scraping 📄
   ↓
5. For each discovered URL:
   - Fetch HTML
   - Try JSON-LD extraction
   - Fall back to HTML pattern matching
   - Extract all available product data
   ↓
6. Save products to database
   ↓
7. Update job status (completed/failed)
   ↓
8. Display results in UI
```

## 📊 Data Model

### Product
- **Identifiers**: id, url, sku
- **Basic Info**: name, brand, category
- **Pricing**: price, currency, sale_price, discount_percentage
- **Content**: description, short_description
- **Technical**: specifications (JSON), features (JSON)
- **Media**: images (JSON), videos (JSON)
- **Availability**: in_stock, stock_quantity
- **Social Proof**: rating, review_count
- **Categorization**: category, categories (JSON), tags (JSON)
- **Metadata**: source_domain, created_at, updated_at
- **Relationships**: scraping_job_id

### Scraping Job
- **Identifiers**: id, url, domain
- **Status**: status (pending/running/completed/failed)
- **Strategy**: strategy (api/sitemap/single_page)
- **Results**: products_found, pages_scraped
- **Error Handling**: error_message
- **Configuration**: config (JSON)
- **Timestamps**: started_at, completed_at, created_at

## 🛠️ Technology Stack

### Backend
- **FastAPI**: Modern, fast web framework
- **SQLAlchemy**: ORM for database operations
- **BeautifulSoup4**: HTML parsing
- **lxml**: Fast XML/HTML processing
- **Requests**: HTTP library
- **Playwright**: JavaScript-rendered sites (optional)

### Data Processing
- **Pandas**: Data manipulation for exports
- **openpyxl**: Excel file generation
- **advertools**: Sitemap parsing

### API Integrations
- **notion-client**: Notion API
- **pyairtable**: Airtable API
- **gspread**: Google Sheets API

### Frontend
- Vanilla JavaScript (no framework dependencies)
- Modern CSS with gradients and animations
- Responsive design

## 🚀 Features

### Intelligent Detection
- ✅ Automatic API/webhook discovery
- ✅ Sitemap parsing with product URL filtering
- ✅ Multiple fallback strategies
- ✅ Structured data extraction (JSON-LD, Open Graph)

### Comprehensive Extraction
- ✅ Product name, description, specifications
- ✅ Pricing with sale detection and discounts
- ✅ Images and videos
- ✅ Stock status and availability
- ✅ Ratings and reviews
- ✅ Categories and breadcrumbs
- ✅ Technical specifications
- ✅ Product features

### Robust Export
- ✅ Excel with formatting
- ✅ CSV for universal compatibility
- ✅ Direct Notion integration
- ✅ Direct Airtable integration
- ✅ Direct Google Sheets integration
- ✅ Selective export (by job or product IDs)

### User Experience
- ✅ Clean, modern web interface
- ✅ Real-time job monitoring
- ✅ Auto-refresh for running jobs
- ✅ Progress tracking
- ✅ Error handling with clear messages
- ✅ Notification system

### Developer Experience
- ✅ RESTful API
- ✅ Comprehensive documentation
- ✅ Easy setup with batch scripts
- ✅ Configurable via .env
- ✅ Extensible architecture
- ✅ Type hints throughout

## 📈 Scalability Considerations

### Current Implementation
- Single-threaded scraping
- SQLite database
- In-process background tasks

### Production Enhancements
1. **Distributed Scraping**:
   - Use Celery with Redis/RabbitMQ
   - Multiple worker processes
   - Task queue management

2. **Database**:
   - Switch to PostgreSQL
   - Add connection pooling
   - Implement caching (Redis)

3. **Rate Limiting**:
   - Add request throttling
   - Implement backoff strategies
   - Respect robots.txt

4. **Monitoring**:
   - Add Prometheus metrics
   - Implement health checks
   - Log aggregation

5. **Storage**:
   - Use S3/MinIO for exports
   - CDN for static assets

## 🔒 Security & Ethics

### Current Measures
- User-agent identification
- Configurable respect for robots.txt
- Request timeout limits
- Error handling to prevent hammering

### Best Practices
- Always check website ToS
- Respect rate limits
- Use appropriate delays
- Don't scrape personal data
- Cache responses when possible

## 🎯 Use Cases

1. **E-commerce Price Monitoring**
   - Track competitor prices
   - Monitor price changes
   - Detect sales and discounts

2. **Market Research**
   - Analyze product offerings
   - Compare specifications
   - Track availability

3. **Product Database Building**
   - Aggregate products from multiple sources
   - Build searchable catalogs
   - Enrich existing data

4. **Inventory Management**
   - Monitor stock levels
   - Track product availability
   - Alert on restocks

## 📝 Future Enhancements

### Planned Features
- [ ] JavaScript rendering support (Playwright/Selenium)
- [ ] Scheduled scraping (cron-like)
- [ ] Webhook notifications
- [ ] Product change detection
- [ ] Historical price tracking
- [ ] Image downloading and storage
- [ ] Multi-language support
- [ ] Custom extraction rules UI
- [ ] Proxy support
- [ ] CAPTCHA handling
- [ ] User authentication
- [ ] Multi-tenant support

### Advanced Strategies
- [ ] Machine learning for field detection
- [ ] Computer vision for price extraction
- [ ] Natural language processing for descriptions
- [ ] Automatic schema detection
- [ ] Smart retry with exponential backoff

## 📦 File Structure

```
Background Agent/
├── config.py              # Configuration management
├── database.py            # Database setup and session
├── main.py               # FastAPI application
├── requirements.txt      # Python dependencies
├── .env.example         # Environment variables template
├── .gitignore           # Git ignore rules
├── README.md            # Project documentation
├── USAGE.md             # User guide
├── PROJECT_OVERVIEW.md  # This file
├── install.bat          # Windows installation script
├── start.bat            # Windows startup script
│
├── models/              # Database models
│   ├── __init__.py
│   ├── product.py       # Product model
│   └── scraping_job.py  # Job model
│
├── scrapers/            # Scraping modules
│   ├── __init__.py
│   ├── webhook_detector.py    # API detection
│   ├── sitemap_parser.py      # Sitemap parsing
│   ├── intelligent_scraper.py # HTML scraping
│   └── strategies/            # Scraping strategies
│       └── __init__.py
│
├── exporters/           # Export modules
│   ├── __init__.py
│   ├── excel_exporter.py      # Excel export
│   ├── csv_exporter.py        # CSV export
│   ├── notion_exporter.py     # Notion integration
│   ├── airtable_exporter.py   # Airtable integration
│   └── sheets_exporter.py     # Google Sheets integration
│
├── utils/               # Utility functions
│   ├── __init__.py
│   └── helpers.py       # Helper functions
│
├── static/              # Frontend files
│   ├── index.html       # Main UI
│   ├── style.css        # Styles
│   └── app.js           # JavaScript
│
└── exports/             # Export output directory
```

## 🤝 Contributing

This is a modular system designed for easy extension:

1. **Add new scrapers**: Implement in `scrapers/strategies/`
2. **Add new exporters**: Create new exporter in `exporters/`
3. **Enhance UI**: Modify `static/` files
4. **Add APIs**: Extend `main.py` with new endpoints
5. **Improve extraction**: Update `intelligent_scraper.py`

## 📄 License

MIT License - feel free to use, modify, and distribute.

## 🙏 Acknowledgments

Built with modern Python best practices and leveraging the excellent open-source ecosystem.

