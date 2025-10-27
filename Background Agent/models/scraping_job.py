"""Scraping job model for tracking scraping sessions."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text, JSON
from sqlalchemy.orm import relationship

from database import Base


class ScrapingJob(Base):
    """Scraping job model."""
    
    __tablename__ = "scraping_jobs"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Job Information
    url = Column(String(2000), nullable=False)
    domain = Column(String(200), index=True)
    status = Column(String(50), default="pending")  # pending, running, completed, failed
    
    # Strategy Used
    strategy = Column(String(100))  # api, webhook, sitemap, single_page, etc.
    
    # Results
    products_found = Column(Integer, default=0)
    pages_scraped = Column(Integer, default=0)
    
    # Error Handling
    error_message = Column(Text)
    
    # Configuration
    config = Column(JSON)  # Scraping configuration
    
    # Timestamps
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    products = relationship("Product", back_populates="scraping_job", cascade="all, delete-orphan")
    
    def to_dict(self):
        """Convert job to dictionary."""
        return {
            "id": self.id,
            "url": self.url,
            "domain": self.domain,
            "status": self.status,
            "strategy": self.strategy,
            "products_found": self.products_found,
            "pages_scraped": self.pages_scraped,
            "error_message": self.error_message,
            "config": self.config,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

