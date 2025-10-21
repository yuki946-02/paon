from sqlalchemy import Column, String, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.core.database import Base


class Integration(Base):
    __tablename__ = "integrations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False)
    service = Column(
        String(50), nullable=False
    )  # salesforce, quickbooks, google_analytics
    credentials = Column(JSON)  # Encrypted OAuth tokens, etc.
    status = Column(String(50), default="pending")  # pending, connected, error, disconnected
    error_message = Column(String(500))
    last_sync = Column(DateTime(timezone=True))
    sync_schedule = Column(String(100))  # Cron expression

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    company = relationship("Company", back_populates="integrations")
