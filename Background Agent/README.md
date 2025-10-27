# Background Agent - Universal Product Scraper

A comprehensive web scraping system that automatically extracts product information from any website using multiple strategies:

## Features

- **Smart Detection**: Automatically detects webhooks/APIs before falling back to scraping
- **Sitemap Parsing**: Discovers product pages through sitemaps
- **Flexible Scraping**: Intelligent extraction of product details regardless of website structure
- **Multi-Format Export**: Export to Excel, Google Sheets, Notion, and Airtable
- **Web UI**: User-friendly interface to manage scraping jobs and view results
- **OAuth Authentication**: One-click account connection for Notion, Google, and Airtable
- **Secure Settings**: Built-in UI for managing API keys with encryption (OAuth or manual entry)

## Product Information Extracted

- Product Name
- Price (current and sale prices)
- Description
- Technical Specifications
- Product Images
- Availability/Stock Status
- Categories
- Reviews/Ratings
- And more...

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Install Playwright browsers (for JavaScript-rendered sites):
```bash
playwright install
```

3. (Optional) Create a `.env` file:
```bash
copy .env.example .env
```

**Note**: API keys for exports can now be configured through the Settings UI (recommended) instead of `.env`

## Usage

### Start the Web Server

```bash
python main.py
```

Then open `http://localhost:8000` in your browser.

### Configure Export Settings (Optional)

To export to Notion, Airtable, or Google Sheets:

#### Option 1: OAuth (Recommended - Simpler)
1. Click **"⚙️ Settings"** in the web interface
2. Click **"🔗 Connect"** button for each service you want to use
3. Authorize access through their login page
4. See [OAUTH_SETUP.md](OAUTH_SETUP.md) for OAuth configuration

#### Option 2: Manual API Keys (Fallback)
1. Go to Settings and expand "Alternative: Manual API Token"
2. Enter your API keys manually
3. Keys are encrypted and stored securely
4. See [SETTINGS_GUIDE.md](SETTINGS_GUIDE.md) for detailed instructions

### API Endpoints

- `POST /api/scrape` - Start a new scraping job
- `GET /api/jobs` - List all scraping jobs
- `GET /api/jobs/{job_id}` - Get job details
- `GET /api/products` - List all products
- `POST /api/export` - Export products to various formats

## Architecture

```
Background Agent/
├── main.py                 # FastAPI application entry point
├── models/                 # Database models
│   ├── __init__.py
│   ├── product.py
│   └── scraping_job.py
├── scrapers/               # Scraping modules
│   ├── __init__.py
│   ├── webhook_detector.py
│   ├── sitemap_parser.py
│   ├── intelligent_scraper.py
│   └── strategies/
│       ├── __init__.py
│       ├── api_strategy.py
│       ├── structured_data.py
│       └── html_parser.py
├── exporters/              # Export functionality
│   ├── __init__.py
│   ├── excel_exporter.py
│   ├── notion_exporter.py
│   ├── airtable_exporter.py
│   └── sheets_exporter.py
├── database.py             # Database configuration
├── config.py               # Application configuration
├── static/                 # Frontend assets
│   ├── index.html
│   ├── style.css
│   └── app.js
└── utils/                  # Utility functions
    ├── __init__.py
    └── helpers.py
```

## License

MIT License

