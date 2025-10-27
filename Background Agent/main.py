"""Main FastAPI application."""
import logging
from datetime import datetime
from typing import List, Optional
from pathlib import Path

from fastapi import FastAPI, BackgroundTasks, HTTPException, Depends, Query, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from pydantic import BaseModel, HttpUrl
from sqlalchemy.orm import Session

from database import get_db, init_db
from models import Product, ScrapingJob, Settings
from scrapers import WebhookDetector, SitemapParser, IntelligentScraper
from exporters import ExcelExporter, CSVExporter, NotionExporter, AirtableExporter, SheetsExporter
from utils.helpers import extract_domain
from oauth_handlers import oauth, OAuthHandler

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Background Agent - Product Scraper",
    description="Universal product scraping system with multiple strategies",
    version="1.0.0"
)

# Initialize database
init_db()

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")


# Pydantic models
class ScrapeRequest(BaseModel):
    """Request model for scraping."""
    url: HttpUrl
    strategy: Optional[str] = "auto"  # auto, api, sitemap, single
    max_products: Optional[int] = 100


class ExportRequest(BaseModel):
    """Request model for export."""
    format: str  # excel, csv, notion, airtable, sheets
    job_id: Optional[int] = None
    product_ids: Optional[List[int]] = None
    # Export-specific parameters
    notion_database_id: Optional[str] = None
    airtable_base_id: Optional[str] = None
    airtable_table_name: Optional[str] = "Products"
    sheets_id: Optional[str] = None


class SettingsUpdate(BaseModel):
    """Request model for updating settings."""
    notion_token: Optional[str] = None
    airtable_api_key: Optional[str] = None
    google_credentials: Optional[str] = None


# Root endpoint
@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the main HTML page."""
    html_path = Path("static/index.html")
    if html_path.exists():
        return FileResponse(html_path)
    return HTMLResponse(content="<h1>Background Agent API</h1><p>API is running. Please create static/index.html for the UI.</p>")


@app.get("/settings", response_class=HTMLResponse)
async def settings_page():
    """Serve the settings page."""
    html_path = Path("static/settings.html")
    if html_path.exists():
        return FileResponse(html_path)
    return HTMLResponse(content="<h1>Settings</h1><p>Settings page not found.</p>")


# Scraping endpoints
@app.post("/api/scrape")
async def start_scrape(
    request: ScrapeRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Start a new scraping job."""
    url = str(request.url)
    domain = extract_domain(url)
    
    # Create job record
    job = ScrapingJob(
        url=url,
        domain=domain,
        status="pending",
        config={"strategy": request.strategy, "max_products": request.max_products}
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    
    # Start scraping in background
    background_tasks.add_task(scrape_products, job.id, url, request.strategy, request.max_products)
    
    logger.info(f"Started scraping job {job.id} for {url}")
    
    return {
        "job_id": job.id,
        "status": "started",
        "url": url
    }


@app.get("/api/jobs")
async def list_jobs(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """List all scraping jobs."""
    jobs = db.query(ScrapingJob).order_by(ScrapingJob.created_at.desc()).offset(skip).limit(limit).all()
    return {
        "jobs": [job.to_dict() for job in jobs],
        "total": db.query(ScrapingJob).count()
    }


@app.get("/api/jobs/{job_id}")
async def get_job(job_id: int, db: Session = Depends(get_db)):
    """Get job details."""
    job = db.query(ScrapingJob).filter(ScrapingJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return job.to_dict()


@app.get("/api/products")
async def list_products(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    job_id: Optional[int] = None,
    domain: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """List all products."""
    query = db.query(Product)
    
    if job_id:
        query = query.filter(Product.scraping_job_id == job_id)
    
    if domain:
        query = query.filter(Product.source_domain == domain)
    
    products = query.order_by(Product.created_at.desc()).offset(skip).limit(limit).all()
    total = query.count()
    
    return {
        "products": [product.to_dict() for product in products],
        "total": total
    }


@app.get("/api/products/{product_id}")
async def get_product(product_id: int, db: Session = Depends(get_db)):
    """Get product details."""
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    return product.to_dict()


@app.post("/api/export")
async def export_products(request: ExportRequest, db: Session = Depends(get_db)):
    """Export products to various formats."""
    # Get products
    if request.product_ids:
        products = db.query(Product).filter(Product.id.in_(request.product_ids)).all()
    elif request.job_id:
        products = db.query(Product).filter(Product.scraping_job_id == request.job_id).all()
    else:
        products = db.query(Product).all()
    
    if not products:
        raise HTTPException(status_code=404, detail="No products found")
    
    product_dicts = [p.to_dict() for p in products]
    
    # Get user API keys
    api_keys = get_user_api_keys(db)
    
    try:
        if request.format == "excel":
            exporter = ExcelExporter()
            filepath = exporter.export(product_dicts)
            return {
                "success": True,
                "format": "excel",
                "filepath": str(filepath),
                "count": len(products)
            }
        
        elif request.format == "csv":
            exporter = CSVExporter()
            filepath = exporter.export(product_dicts)
            return {
                "success": True,
                "format": "csv",
                "filepath": str(filepath),
                "count": len(products)
            }
        
        elif request.format == "notion":
            if not request.notion_database_id:
                raise HTTPException(status_code=400, detail="notion_database_id required")
            
            if not api_keys["notion_token"]:
                raise HTTPException(status_code=400, detail="Notion API token not configured. Please add it in Settings.")
            
            exporter = NotionExporter(api_token=api_keys["notion_token"])
            result = exporter.export(product_dicts, request.notion_database_id)
            return {
                "success": True,
                "format": "notion",
                **result
            }
        
        elif request.format == "airtable":
            if not request.airtable_base_id:
                raise HTTPException(status_code=400, detail="airtable_base_id required")
            
            if not api_keys["airtable_api_key"]:
                raise HTTPException(status_code=400, detail="Airtable API key not configured. Please add it in Settings.")
            
            exporter = AirtableExporter(api_key=api_keys["airtable_api_key"])
            result = exporter.export(
                product_dicts,
                request.airtable_base_id,
                request.airtable_table_name
            )
            return {
                "success": True,
                "format": "airtable",
                **result
            }
        
        elif request.format == "sheets":
            if not api_keys["google_credentials"]:
                raise HTTPException(status_code=400, detail="Google credentials not configured. Please connect your Google account or add service account credentials in Settings.")
            
            exporter = SheetsExporter(credentials_json=api_keys["google_credentials"])
            result = exporter.export(product_dicts, spreadsheet_id=request.sheets_id)
            return {
                "success": True,
                "format": "sheets",
                **result
            }
        
        else:
            raise HTTPException(status_code=400, detail=f"Unsupported format: {request.format}")
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Export error: {e}")
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")


@app.delete("/api/jobs/{job_id}")
async def delete_job(job_id: int, db: Session = Depends(get_db)):
    """Delete a scraping job and its products."""
    job = db.query(ScrapingJob).filter(ScrapingJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    db.delete(job)
    db.commit()
    
    return {"success": True, "message": "Job deleted"}


@app.delete("/api/products/{product_id}")
async def delete_product(product_id: int, db: Session = Depends(get_db)):
    """Delete a product."""
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    db.delete(product)
    db.commit()
    
    return {"success": True, "message": "Product deleted"}


# Settings endpoints
@app.get("/api/settings")
async def get_settings(db: Session = Depends(get_db)):
    """Get user settings (without exposing API keys)."""
    settings = db.query(Settings).filter(Settings.user_id == "default").first()
    
    if not settings:
        # Create default settings
        settings = Settings(user_id="default")
        db.add(settings)
        db.commit()
        db.refresh(settings)
    
    return settings.to_dict(include_keys=False)


@app.get("/api/settings/keys")
async def get_settings_with_keys(db: Session = Depends(get_db)):
    """Get user settings including API keys (for settings page)."""
    settings = db.query(Settings).filter(Settings.user_id == "default").first()
    
    if not settings:
        # Create default settings
        settings = Settings(user_id="default")
        db.add(settings)
        db.commit()
        db.refresh(settings)
    
    return settings.to_dict(include_keys=True)


@app.put("/api/settings")
async def update_settings(
    settings_update: SettingsUpdate,
    db: Session = Depends(get_db)
):
    """Update user settings."""
    settings = db.query(Settings).filter(Settings.user_id == "default").first()
    
    if not settings:
        settings = Settings(user_id="default")
        db.add(settings)
    
    # Update API keys (encrypt them)
    if settings_update.notion_token is not None:
        if settings_update.notion_token:
            settings.notion_token = settings.encrypt_value(settings_update.notion_token)
        else:
            settings.notion_token = None
    
    if settings_update.airtable_api_key is not None:
        if settings_update.airtable_api_key:
            settings.airtable_api_key = settings.encrypt_value(settings_update.airtable_api_key)
        else:
            settings.airtable_api_key = None
    
    if settings_update.google_credentials is not None:
        if settings_update.google_credentials:
            settings.google_credentials = settings.encrypt_value(settings_update.google_credentials)
        else:
            settings.google_credentials = None
    
    settings.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(settings)
    
    return {
        "success": True,
        "message": "Settings updated successfully",
        "settings": settings.to_dict(include_keys=False)
    }


@app.delete("/api/settings")
async def clear_settings(db: Session = Depends(get_db)):
    """Clear all API keys and OAuth connections."""
    settings = db.query(Settings).filter(Settings.user_id == "default").first()
    
    if settings:
        # Clear manual API keys
        settings.notion_token = None
        settings.airtable_api_key = None
        settings.google_credentials = None
        
        # Clear OAuth tokens
        settings.notion_oauth_token = None
        settings.notion_refresh_token = None
        settings.notion_workspace_name = None
        
        settings.airtable_oauth_token = None
        settings.airtable_refresh_token = None
        settings.airtable_user_email = None
        
        settings.google_oauth_token = None
        settings.google_refresh_token = None
        settings.google_user_email = None
        
        settings.updated_at = datetime.utcnow()
        db.commit()
    
    return {"success": True, "message": "Settings cleared"}


# OAuth endpoints

@app.get("/api/oauth/status")
async def oauth_status():
    """Get OAuth configuration status."""
    return {
        "notion_available": OAuthHandler.is_oauth_configured('notion'),
        "google_available": OAuthHandler.is_oauth_configured('google'),
        "airtable_available": OAuthHandler.is_oauth_configured('airtable'),
    }


@app.get("/api/oauth/notion/authorize")
async def notion_authorize(request: Request):
    """Start Notion OAuth flow."""
    if not OAuthHandler.is_oauth_configured('notion'):
        raise HTTPException(status_code=400, detail="Notion OAuth not configured")
    
    redirect_uri = f"{settings.APP_URL}/api/oauth/notion/callback"
    return await oauth.notion.authorize_redirect(request, redirect_uri)


@app.get("/api/oauth/notion/callback")
async def notion_callback(request: Request, db: Session = Depends(get_db)):
    """Handle Notion OAuth callback."""
    try:
        token = await oauth.notion.authorize_access_token(request)
        
        # Get workspace info
        user_info = await OAuthHandler.get_notion_user_info(token['access_token'])
        
        # Store tokens
        settings_obj = db.query(Settings).filter(Settings.user_id == "default").first()
        if not settings_obj:
            settings_obj = Settings(user_id="default")
            db.add(settings_obj)
        
        settings_obj.notion_oauth_token = settings_obj.encrypt_value(token['access_token'])
        settings_obj.notion_workspace_name = user_info.get('workspace_name')
        settings_obj.updated_at = datetime.utcnow()
        
        db.commit()
        
        # Redirect to settings page
        return RedirectResponse(url="/static/settings.html?notion=success")
    
    except Exception as e:
        logger.error(f"Notion OAuth error: {e}")
        return RedirectResponse(url="/static/settings.html?notion=error")


@app.get("/api/oauth/google/authorize")
async def google_authorize(request: Request):
    """Start Google OAuth flow."""
    if not OAuthHandler.is_oauth_configured('google'):
        raise HTTPException(status_code=400, detail="Google OAuth not configured")
    
    redirect_uri = f"{settings.APP_URL}/api/oauth/google/callback"
    return await oauth.google.authorize_redirect(request, redirect_uri)


@app.get("/api/oauth/google/callback")
async def google_callback(request: Request, db: Session = Depends(get_db)):
    """Handle Google OAuth callback."""
    try:
        token = await oauth.google.authorize_access_token(request)
        
        # Get user info
        user_info = await OAuthHandler.get_google_user_info(token['access_token'])
        
        # Store tokens
        settings_obj = db.query(Settings).filter(Settings.user_id == "default").first()
        if not settings_obj:
            settings_obj = Settings(user_id="default")
            db.add(settings_obj)
        
        settings_obj.google_oauth_token = settings_obj.encrypt_value(token['access_token'])
        if token.get('refresh_token'):
            settings_obj.google_refresh_token = settings_obj.encrypt_value(token['refresh_token'])
        settings_obj.google_user_email = user_info.get('email')
        settings_obj.updated_at = datetime.utcnow()
        
        db.commit()
        
        # Redirect to settings page
        return RedirectResponse(url="/static/settings.html?google=success")
    
    except Exception as e:
        logger.error(f"Google OAuth error: {e}")
        return RedirectResponse(url="/static/settings.html?google=error")


@app.get("/api/oauth/airtable/authorize")
async def airtable_authorize(request: Request):
    """Start Airtable OAuth flow."""
    if not OAuthHandler.is_oauth_configured('airtable'):
        raise HTTPException(status_code=400, detail="Airtable OAuth not configured")
    
    redirect_uri = f"{settings.APP_URL}/api/oauth/airtable/callback"
    return await oauth.airtable.authorize_redirect(request, redirect_uri)


@app.get("/api/oauth/airtable/callback")
async def airtable_callback(request: Request, db: Session = Depends(get_db)):
    """Handle Airtable OAuth callback."""
    try:
        token = await oauth.airtable.authorize_access_token(request)
        
        # Get user info
        user_info = await OAuthHandler.get_airtable_user_info(token['access_token'])
        
        # Store tokens
        settings_obj = db.query(Settings).filter(Settings.user_id == "default").first()
        if not settings_obj:
            settings_obj = Settings(user_id="default")
            db.add(settings_obj)
        
        settings_obj.airtable_oauth_token = settings_obj.encrypt_value(token['access_token'])
        if token.get('refresh_token'):
            settings_obj.airtable_refresh_token = settings_obj.encrypt_value(token['refresh_token'])
        settings_obj.airtable_user_email = user_info.get('email')
        settings_obj.updated_at = datetime.utcnow()
        
        db.commit()
        
        # Redirect to settings page
        return RedirectResponse(url="/static/settings.html?airtable=success")
    
    except Exception as e:
        logger.error(f"Airtable OAuth error: {e}")
        return RedirectResponse(url="/static/settings.html?airtable=error")


@app.delete("/api/oauth/{service}/disconnect")
async def disconnect_oauth(service: str, db: Session = Depends(get_db)):
    """Disconnect OAuth for a specific service."""
    if service not in ['notion', 'google', 'airtable']:
        raise HTTPException(status_code=400, detail="Invalid service")
    
    settings_obj = db.query(Settings).filter(Settings.user_id == "default").first()
    if not settings_obj:
        return {"success": True, "message": "No settings found"}
    
    if service == 'notion':
        settings_obj.notion_oauth_token = None
        settings_obj.notion_refresh_token = None
        settings_obj.notion_workspace_name = None
    elif service == 'google':
        settings_obj.google_oauth_token = None
        settings_obj.google_refresh_token = None
        settings_obj.google_user_email = None
    elif service == 'airtable':
        settings_obj.airtable_oauth_token = None
        settings_obj.airtable_refresh_token = None
        settings_obj.airtable_user_email = None
    
    settings_obj.updated_at = datetime.utcnow()
    db.commit()
    
    return {"success": True, "message": f"{service.title()} disconnected"}


# Helper function to get user API keys
def get_user_api_keys(db: Session) -> dict:
    """Get decrypted API keys for current user (OAuth takes priority)."""
    settings_obj = db.query(Settings).filter(Settings.user_id == "default").first()
    
    if not settings_obj:
        return {
            "notion_token": None,
            "airtable_api_key": None,
            "google_credentials": None
        }
    
    # For Notion: OAuth token takes priority
    notion_token = None
    if settings_obj.notion_oauth_token:
        notion_token = settings_obj.decrypt_value(settings_obj.notion_oauth_token)
    elif settings_obj.notion_token:
        notion_token = settings_obj.decrypt_value(settings_obj.notion_token)
    
    # For Airtable: OAuth token takes priority
    airtable_key = None
    if settings_obj.airtable_oauth_token:
        airtable_key = settings_obj.decrypt_value(settings_obj.airtable_oauth_token)
    elif settings_obj.airtable_api_key:
        airtable_key = settings_obj.decrypt_value(settings_obj.airtable_api_key)
    
    # For Google: OAuth token takes priority, but we need to handle credentials differently
    google_credentials = None
    if settings_obj.google_oauth_token:
        # For OAuth, we'll pass the access token directly
        google_credentials = {
            'type': 'oauth',
            'access_token': settings_obj.decrypt_value(settings_obj.google_oauth_token),
            'refresh_token': settings_obj.decrypt_value(settings_obj.google_refresh_token) if settings_obj.google_refresh_token else None
        }
    elif settings_obj.google_credentials:
        google_credentials = settings_obj.decrypt_value(settings_obj.google_credentials)
    
    return {
        "notion_token": notion_token,
        "airtable_api_key": airtable_key,
        "google_credentials": google_credentials
    }


# Background scraping function
def scrape_products(job_id: int, url: str, strategy: str, max_products: int):
    """Background task to scrape products."""
    db = next(get_db())
    
    try:
        job = db.query(ScrapingJob).filter(ScrapingJob.id == job_id).first()
        job.status = "running"
        job.started_at = datetime.utcnow()
        db.commit()
        
        products_data = []
        
        # Strategy 1: Try API/Webhook detection
        if strategy in ["auto", "api"]:
            logger.info(f"Trying API detection for {url}")
            detector = WebhookDetector()
            api_info = detector.detect_api(url)
            
            if api_info:
                logger.info(f"Found API: {api_info}")
                job.strategy = "api"
                db.commit()
                
                products_data = detector.fetch_products_from_api(api_info)
                
                if products_data:
                    logger.info(f"Fetched {len(products_data)} products from API")
        
        # Strategy 2: Try Sitemap
        if not products_data and strategy in ["auto", "sitemap"]:
            logger.info(f"Trying sitemap parsing for {url}")
            sitemap_parser = SitemapParser()
            product_urls = sitemap_parser.get_all_product_urls(url, max_urls=max_products)
            
            if product_urls:
                logger.info(f"Found {len(product_urls)} product URLs in sitemap")
                job.strategy = "sitemap"
                db.commit()
                
                scraper = IntelligentScraper()
                for product_url in product_urls[:max_products]:
                    product_data = scraper.scrape_product(product_url)
                    if product_data:
                        products_data.append(product_data)
                    
                    # Update progress
                    job.pages_scraped = len(products_data)
                    db.commit()
        
        # Strategy 3: Single page scraping
        if not products_data and strategy in ["auto", "single"]:
            logger.info(f"Trying single page scraping for {url}")
            job.strategy = "single_page"
            db.commit()
            
            scraper = IntelligentScraper()
            product_data = scraper.scrape_product(url)
            if product_data:
                products_data.append(product_data)
        
        # Save products to database
        for product_data in products_data:
            product = Product(
                scraping_job_id=job_id,
                name=product_data.get('name'),
                url=product_data.get('url'),
                sku=product_data.get('sku'),
                brand=product_data.get('brand'),
                price=product_data.get('price'),
                currency=product_data.get('currency'),
                sale_price=product_data.get('sale_price'),
                discount_percentage=product_data.get('discount_percentage'),
                description=product_data.get('description'),
                short_description=product_data.get('short_description'),
                specifications=product_data.get('specifications'),
                features=product_data.get('features'),
                images=product_data.get('images'),
                videos=product_data.get('videos'),
                in_stock=product_data.get('in_stock'),
                stock_quantity=product_data.get('stock_quantity'),
                category=product_data.get('category'),
                categories=product_data.get('categories'),
                tags=product_data.get('tags'),
                rating=product_data.get('rating'),
                review_count=product_data.get('review_count'),
                additional_data=product_data.get('additional_data'),
                source_domain=product_data.get('source_domain'),
            )
            db.add(product)
        
        db.commit()
        
        # Update job status
        job.status = "completed"
        job.completed_at = datetime.utcnow()
        job.products_found = len(products_data)
        db.commit()
        
        logger.info(f"Job {job_id} completed. Found {len(products_data)} products")
    
    except Exception as e:
        logger.error(f"Error in scraping job {job_id}: {e}")
        job = db.query(ScrapingJob).filter(ScrapingJob.id == job_id).first()
        job.status = "failed"
        job.error_message = str(e)
        job.completed_at = datetime.utcnow()
        db.commit()
    
    finally:
        db.close()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

