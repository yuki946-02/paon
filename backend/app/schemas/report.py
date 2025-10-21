from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import uuid


class ReportBase(BaseModel):
    week: str
    year: int


class ReportCreate(ReportBase):
    pdf_url: Optional[str] = None
    html_content: Optional[str] = None
    markdown_content: Optional[str] = None
    max_threat_score: Optional[int] = None


class Report(ReportBase):
    id: uuid.UUID
    company_id: uuid.UUID
    pdf_url: Optional[str] = None
    html_content: Optional[str] = None
    markdown_content: Optional[str] = None
    max_threat_score: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True
