# Usage Guide - Background Agent

## Quick Start

### Windows

1. **Install**:
   ```bash
   install.bat
   ```

2. **Start the application**:
   ```bash
   start.bat
   ```

3. **Open your browser**: Navigate to `http://localhost:8000`

### Linux/Mac

1. **Install**:
   ```bash
   pip install -r requirements.txt
   playwright install chromium
   cp .env.example .env
   ```

2. **Start**:
   ```bash
   python main.py
   ```

3. **Open your browser**: Navigate to `http://localhost:8000`

## Using the Web Interface

### 1. Start a Scraping Job

1. Enter the website URL you want to scrape
2. Select a scraping strategy:
   - **Auto**: Tries all methods (recommended)
   - **API/Webhook Only**: Only checks for APIs
   - **Sitemap Only**: Only uses sitemap
   - **Single Page**: Scrapes only the provided URL

3. Set max products limit
4. Click "Start Scraping"

### 2. Monitor Jobs

- Jobs are listed in the "Scraping Jobs" section
- Status indicators:
  - 🟡 **Pending**: Job queued
  - 🔵 **Running**: Currently scraping
  - 🟢 **Completed**: Successfully finished
  - 🔴 **Failed**: Error occurred

- The page auto-refreshes every 5 seconds when jobs are running

### 3. View Products

- All scraped products appear in the "Products" section
- Each product shows:
  - Name and image
  - Price (with sale price if available)
  - Description
  - Brand, SKU, rating
  - Stock status
  - Source domain

### 4. Export Products

#### Excel/CSV Export
- Click "Export Excel" or "Export CSV"
- File will be saved to `exports/` folder
- You'll see a notification with the file path

#### Notion Export
1. Click "Export Notion"
2. Enter your Notion database ID
3. Make sure `NOTION_TOKEN` is set in `.env`
4. Click "Export to Notion"

#### Airtable Export
1. Click "Export Airtable"
2. Enter your Airtable base ID and table name
3. Make sure `AIRTABLE_API_KEY` is set in `.env`
4. Click "Export to Airtable"

#### Google Sheets Export
1. Click "Export Sheets"
2. (Optional) Enter existing spreadsheet ID
3. Make sure `GOOGLE_CREDENTIALS_PATH` is set in `.env`
4. Click "Export to Google Sheets"

## API Usage

### Start Scraping Job

```bash
curl -X POST "http://localhost:8000/api/scrape" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://example.com/products",
    "strategy": "auto",
    "max_products": 100
  }'
```

### List All Jobs

```bash
curl "http://localhost:8000/api/jobs?limit=50"
```

### Get Job Details

```bash
curl "http://localhost:8000/api/jobs/{job_id}"
```

### List All Products

```bash
curl "http://localhost:8000/api/products?limit=100"
```

### Filter Products by Job

```bash
curl "http://localhost:8000/api/products?job_id=1"
```

### Filter Products by Domain

```bash
curl "http://localhost:8000/api/products?domain=example.com"
```

### Export Products to Excel

```bash
curl -X POST "http://localhost:8000/api/export" \
  -H "Content-Type: application/json" \
  -d '{
    "format": "excel"
  }'
```

### Export to Notion

```bash
curl -X POST "http://localhost:8000/api/export" \
  -H "Content-Type: application/json" \
  -d '{
    "format": "notion",
    "notion_database_id": "your-database-id"
  }'
```

### Export Specific Products

```bash
curl -X POST "http://localhost:8000/api/export" \
  -H "Content-Type: application/json" \
  -d '{
    "format": "excel",
    "product_ids": [1, 2, 3, 4, 5]
  }'
```

### Delete Job

```bash
curl -X DELETE "http://localhost:8000/api/jobs/{job_id}"
```

### Delete Product

```bash
curl -X DELETE "http://localhost:8000/api/products/{product_id}"
```

## Configuration

Edit the `.env` file to configure:

### Database
- `DATABASE_URL`: Database connection string (default: SQLite)

### API Keys (for exports)
- `NOTION_TOKEN`: Your Notion integration token
- `AIRTABLE_API_KEY`: Your Airtable API key
- `GOOGLE_CREDENTIALS_PATH`: Path to Google service account credentials

### Scraping Settings
- `MAX_CONCURRENT_REQUESTS`: Max simultaneous requests (default: 5)
- `REQUEST_TIMEOUT`: Request timeout in seconds (default: 30)
- `USER_AGENT`: User agent string for requests
- `RESPECT_ROBOTS_TXT`: Whether to respect robots.txt (default: true)

## Getting API Keys

### Notion
1. Go to https://www.notion.so/my-integrations
2. Create a new integration
3. Copy the "Internal Integration Token"
4. Share your database with the integration

### Airtable
1. Go to https://airtable.com/create/tokens
2. Create a new token
3. Give it access to your base
4. Copy the token

### Google Sheets
1. Go to Google Cloud Console
2. Create a service account
3. Download the JSON credentials
4. Share your spreadsheet with the service account email

## Tips & Best Practices

1. **Start Small**: Test with `max_products: 10` first
2. **Use Auto Strategy**: It tries all methods automatically
3. **Respect Rate Limits**: Don't scrape too aggressively
4. **Check robots.txt**: Respect website scraping policies
5. **Monitor Jobs**: Keep an eye on the status
6. **Regular Exports**: Export data regularly to avoid loss

## Troubleshooting

### No Products Found
- Try a different URL (product page or listing page)
- Check if the website blocks bots
- Try "Single Page" strategy on a specific product page

### Export Fails
- Verify API keys in `.env` file
- Check database/spreadsheet permissions
- Look at error message in notification

### Scraping Slow
- Reduce `max_products`
- Check your internet connection
- Some websites are naturally slow

### Database Errors
- Delete `products.db` and restart
- Check file permissions
- Ensure enough disk space

## Support

For issues or questions:
1. Check the logs in the terminal
2. Review error messages in the UI
3. Verify your configuration in `.env`
4. Check the README.md for more information

