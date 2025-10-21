from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import uuid


class CompanyBase(BaseModel):
    name: str
    industry: Optional[str] = None
    employee_count: Optional[int] = None
    annual_revenue: Optional[str] = None
    market_share: Optional[str] = None
    main_products: Optional[str] = None
    main_competitors: Optional[str] = None


class CompanyCreate(CompanyBase):
    pass


class CompanyUpdate(BaseModel):
    name: Optional[str] = None
    industry: Optional[str] = None
    employee_count: Optional[int] = None
    annual_revenue: Optional[str] = None
    market_share: Optional[str] = None
    main_products: Optional[str] = None
    main_competitors: Optional[str] = None


class Company(CompanyBase):
    id: uuid.UUID
    created_at: datetime

    class Config:
        from_attributes = True
