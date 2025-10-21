from sqlalchemy import Column, String, DateTime, ForeignKey, JSON, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.core.database import Base


class AttackScenario(Base):
    __tablename__ = "attack_scenarios"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False)
    competitor_id = Column(
        UUID(as_uuid=True), ForeignKey("synthetic_competitors.id"), nullable=False
    )
    week = Column(String(20), nullable=False)  # Format: "2025-W43"
    attack_type = Column(String(50), nullable=False)  # pricing, product, market, channel, talent
    title = Column(String(255), nullable=False)
    description = Column(String(2000))
    content = Column(JSON, nullable=False)  # Full scenario details
    threat_score = Column(Integer, nullable=False)  # 0-100
    probability = Column(Integer, nullable=False)  # 0-100
    impact = Column(Integer, nullable=False)  # 0-100

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    company = relationship("Company", back_populates="attack_scenarios")
    competitor = relationship("SyntheticCompetitor", back_populates="attack_scenarios")
