from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.api.dependencies import get_current_user, get_current_active_admin
from app.models.user import User as UserModel
from app.schemas.user import User

router = APIRouter()


@router.get("/me", response_model=User)
def get_current_user_info(
    current_user: UserModel = Depends(get_current_user),
):
    """Get current user information"""
    return current_user


@router.get("/", response_model=List[User])
def list_users(
    current_user: UserModel = Depends(get_current_active_admin),
    db: Session = Depends(get_db),
):
    """List all users in the company (admin only)"""
    users = (
        db.query(UserModel)
        .filter(UserModel.company_id == current_user.company_id)
        .all()
    )
    return users


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: str,
    current_user: UserModel = Depends(get_current_active_admin),
    db: Session = Depends(get_db),
):
    """Delete a user (admin only)"""
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    if user.company_id != current_user.company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this user",
        )

    db.delete(user)
    db.commit()
    return None
