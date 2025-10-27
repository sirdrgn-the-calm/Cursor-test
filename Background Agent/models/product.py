"""Product model for storing scraped product information."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship

from database import Base


class Product(Base):
    """Product model."""
    
    __tablename__ = "products"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Basic Information
    name = Column(String(500), nullable=False, index=True)
    url = Column(String(2000), unique=True, nullable=False)
    sku = Column(String(200), index=True)
    brand = Column(String(200), index=True)
    
    # Pricing
    price = Column(Float)
    currency = Column(String(10))
    sale_price = Column(Float)
    discount_percentage = Column(Float)
    
    # Description & Details
    description = Column(Text)
    short_description = Column(Text)
    
    # Technical Information (stored as JSON)
    specifications = Column(JSON)  # Technical specs as key-value pairs
    features = Column(JSON)  # List of features
    
    # Media
    images = Column(JSON)  # List of image URLs
    videos = Column(JSON)  # List of video URLs
    
    # Availability
    in_stock = Column(String(50))
    stock_quantity = Column(Integer)
    
    # Categories & Tags
    category = Column(String(200))
    categories = Column(JSON)  # Breadcrumb categories
    tags = Column(JSON)  # Product tags
    
    # Reviews & Ratings
    rating = Column(Float)
    review_count = Column(Integer)
    
    # Additional Data
    additional_data = Column(JSON)  # Any extra information
    
    # Metadata
    source_domain = Column(String(200), index=True)
    scraping_job_id = Column(Integer, ForeignKey("scraping_jobs.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    scraping_job = relationship("ScrapingJob", back_populates="products")
    
    def to_dict(self):
        """Convert product to dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "url": self.url,
            "sku": self.sku,
            "brand": self.brand,
            "price": self.price,
            "currency": self.currency,
            "sale_price": self.sale_price,
            "discount_percentage": self.discount_percentage,
            "description": self.description,
            "short_description": self.short_description,
            "specifications": self.specifications,
            "features": self.features,
            "images": self.images,
            "videos": self.videos,
            "in_stock": self.in_stock,
            "stock_quantity": self.stock_quantity,
            "category": self.category,
            "categories": self.categories,
            "tags": self.tags,
            "rating": self.rating,
            "review_count": self.review_count,
            "additional_data": self.additional_data,
            "source_domain": self.source_domain,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

