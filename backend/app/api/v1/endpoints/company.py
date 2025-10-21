from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.dependencies import get_current_user
from app.models.user import User as UserModel
from app.models.company import Company as CompanyModel
from app.schemas.company import Company, CompanyUpdate

router = APIRouter()


@router.get("/me", response_model=Company)
def get_current_company(
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get the current user's company"""
    company = db.query(CompanyModel).filter(CompanyModel.id == current_user.company_id).first()
    if not company:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Company not found",
        )
    return company


@router.put("/me", response_model=Company)
def update_current_company(
    company_update: CompanyUpdate,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update the current user's company information (admin only)"""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions",
        )

    company = db.query(CompanyModel).filter(CompanyModel.id == current_user.company_id).first()
    if not company:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Company not found",
        )

    # Update company fields
    for field, value in company_update.dict(exclude_unset=True).items():
        setattr(company, field, value)

    db.commit()
    db.refresh(company)
    return company
