from pydantic import BaseModel
from typing import Dict, Any, Optional
from datetime import datetime
import uuid


class CompanyDataBase(BaseModel):
    data_type: str
    period: str
    metrics: Dict[str, Any]
    source: str
    metadata: Optional[Dict[str, Any]] = None


class CompanyDataCreate(CompanyDataBase):
    pass


class CompanyData(CompanyDataBase):
    id: uuid.UUID
    company_id: uuid.UUID
    imported_at: datetime

    class Config:
        from_attributes = True
