from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import uuid

from app.core.database import get_db
from app.api.dependencies import get_current_user
from app.models.user import User as UserModel
from app.models.integration import Integration as IntegrationModel
from app.schemas.integration import Integration, IntegrationCreate, IntegrationUpdate

router = APIRouter()


@router.get("/", response_model=List[Integration])
def list_integrations(
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List all integrations for the current company"""
    integrations = (
        db.query(IntegrationModel)
        .filter(IntegrationModel.company_id == current_user.company_id)
        .all()
    )
    return integrations


@router.post("/", response_model=Integration, status_code=status.HTTP_201_CREATED)
def create_integration(
    integration_in: IntegrationCreate,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create a new integration"""
    # Check if integration already exists for this service
    existing = (
        db.query(IntegrationModel)
        .filter(
            IntegrationModel.company_id == current_user.company_id,
            IntegrationModel.service == integration_in.service,
        )
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Integration for {integration_in.service} already exists",
        )

    integration = IntegrationModel(
        company_id=current_user.company_id,
        **integration_in.dict(),
    )
    db.add(integration)
    db.commit()
    db.refresh(integration)
    return integration


@router.get("/{integration_id}", response_model=Integration)
def get_integration(
    integration_id: uuid.UUID,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get a specific integration"""
    integration = (
        db.query(IntegrationModel)
        .filter(IntegrationModel.id == integration_id)
        .first()
    )
    if not integration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Integration not found",
        )

    if integration.company_id != current_user.company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this integration",
        )

    return integration


@router.put("/{integration_id}", response_model=Integration)
def update_integration(
    integration_id: uuid.UUID,
    integration_update: IntegrationUpdate,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update an integration"""
    integration = (
        db.query(IntegrationModel)
        .filter(IntegrationModel.id == integration_id)
        .first()
    )
    if not integration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Integration not found",
        )

    if integration.company_id != current_user.company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this integration",
        )

    for field, value in integration_update.dict(exclude_unset=True).items():
        setattr(integration, field, value)

    db.commit()
    db.refresh(integration)
    return integration


@router.delete("/{integration_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_integration(
    integration_id: uuid.UUID,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete an integration"""
    integration = (
        db.query(IntegrationModel)
        .filter(IntegrationModel.id == integration_id)
        .first()
    )
    if not integration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Integration not found",
        )

    if integration.company_id != current_user.company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this integration",
        )

    db.delete(integration)
    db.commit()
    return None


@router.post("/{integration_id}/sync", status_code=status.HTTP_202_ACCEPTED)
def sync_integration(
    integration_id: uuid.UUID,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Trigger manual sync for an integration"""
    integration = (
        db.query(IntegrationModel)
        .filter(IntegrationModel.id == integration_id)
        .first()
    )
    if not integration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Integration not found",
        )

    if integration.company_id != current_user.company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to sync this integration",
        )

    # TODO: Trigger background job to sync data
    # from app.services.integrations import sync_integration_data
    # sync_integration_data.delay(integration_id)

    return {"message": "Sync started", "integration_id": integration_id}
