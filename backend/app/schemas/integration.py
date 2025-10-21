from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime
import uuid


class IntegrationBase(BaseModel):
    service: str  # salesforce, quickbooks, google_analytics
    sync_schedule: Optional[str] = None


class IntegrationCreate(IntegrationBase):
    credentials: Optional[Dict[str, Any]] = None


class IntegrationUpdate(BaseModel):
    credentials: Optional[Dict[str, Any]] = None
    status: Optional[str] = None
    error_message: Optional[str] = None
    last_sync: Optional[datetime] = None


class Integration(IntegrationBase):
    id: uuid.UUID
    company_id: uuid.UUID
    status: str
    error_message: Optional[str] = None
    last_sync: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
