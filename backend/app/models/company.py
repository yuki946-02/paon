from sqlalchemy import Column, String, DateTime, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.core.database import Base


class Company(Base):
    __tablename__ = "companies"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    industry = Column(String(100))
    employee_count = Column(Integer)
    annual_revenue = Column(String(100))
    market_share = Column(String(50))
    main_products = Column(String(500))
    main_competitors = Column(String(500))

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    users = relationship("User", back_populates="company")
    synthetic_competitors = relationship("SyntheticCompetitor", back_populates="company")
    attack_scenarios = relationship("AttackScenario", back_populates="company")
    reports = relationship("Report", back_populates="company")
    company_data = relationship("CompanyData", back_populates="company")
    integrations = relationship("Integration", back_populates="company")
