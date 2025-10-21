from sqlalchemy import Column, String, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.core.database import Base


class CompanyData(Base):
    __tablename__ = "company_data"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False)
    data_type = Column(
        String(50), nullable=False
    )  # financial, customer, sales, analytics, etc.
    period = Column(String(20), nullable=False)  # Format: "2025-09" for monthly
    metrics = Column(JSON, nullable=False)  # Actual data metrics
    metadata = Column(JSON)  # Source info, import timestamp, etc.
    source = Column(String(100))  # salesforce, quickbooks, google_analytics, manual

    imported_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    company = relationship("Company", back_populates="company_data")
