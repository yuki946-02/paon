from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid

from app.core.database import get_db
from app.api.dependencies import get_current_user
from app.models.user import User as UserModel
from app.models.attack_scenario import AttackScenario as AttackScenarioModel
from app.schemas.attack_scenario import AttackScenario

router = APIRouter()


@router.get("/", response_model=List[AttackScenario])
def list_scenarios(
    week: Optional[str] = None,
    attack_type: Optional[str] = None,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List all attack scenarios for the current company"""
    query = db.query(AttackScenarioModel).filter(
        AttackScenarioModel.company_id == current_user.company_id
    )

    if week:
        query = query.filter(AttackScenarioModel.week == week)

    if attack_type:
        query = query.filter(AttackScenarioModel.attack_type == attack_type)

    scenarios = query.order_by(AttackScenarioModel.threat_score.desc()).all()
    return scenarios


@router.get("/{scenario_id}", response_model=AttackScenario)
def get_scenario(
    scenario_id: uuid.UUID,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get a specific attack scenario"""
    scenario = (
        db.query(AttackScenarioModel)
        .filter(AttackScenarioModel.id == scenario_id)
        .first()
    )
    if not scenario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scenario not found",
        )

    if scenario.company_id != current_user.company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this scenario",
        )

    return scenario


@router.get("/week/{week}", response_model=List[AttackScenario])
def get_scenarios_by_week(
    week: str,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get all scenarios for a specific week"""
    scenarios = (
        db.query(AttackScenarioModel)
        .filter(
            AttackScenarioModel.company_id == current_user.company_id,
            AttackScenarioModel.week == week,
        )
        .order_by(AttackScenarioModel.threat_score.desc())
        .all()
    )
    return scenarios
