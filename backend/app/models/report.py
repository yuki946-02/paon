from sqlalchemy import Column, String, DateTime, ForeignKey, Text, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.core.database import Base


class Report(Base):
    __tablename__ = "reports"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False)
    week = Column(String(20), nullable=False)  # Format: "2025-W43"
    year = Column(Integer, nullable=False)
    pdf_url = Column(String(500))
    html_content = Column(Text)
    markdown_content = Column(Text)
    max_threat_score = Column(Integer)  # Highest threat score in the report

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    company = relationship("Company", back_populates="reports")
