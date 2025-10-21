from pydantic import BaseModel
from typing import Dict, Any, Optional
from datetime import datetime
import uuid


class AttackScenarioBase(BaseModel):
    week: str
    attack_type: str
    title: str
    description: Optional[str] = None
    content: Dict[str, Any]
    threat_score: int
    probability: int
    impact: int


class AttackScenarioCreate(AttackScenarioBase):
    competitor_id: uuid.UUID


class AttackScenario(AttackScenarioBase):
    id: uuid.UUID
    company_id: uuid.UUID
    competitor_id: uuid.UUID
    created_at: datetime

    class Config:
        from_attributes = True
