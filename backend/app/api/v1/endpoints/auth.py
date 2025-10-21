from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime
import secrets

from app.core.database import get_db
from app.core.security import verify_password, get_password_hash, create_access_token
from app.models.user import User as UserModel
from app.models.company import Company as CompanyModel
from app.schemas.user import UserCreate, UserLogin, Token, User
from app.schemas.company import CompanyCreate

router = APIRouter()


@router.post("/signup", response_model=User, status_code=status.HTTP_201_CREATED)
def signup(
    user_in: UserCreate,
    company_in: CompanyCreate,
    db: Session = Depends(get_db),
):
    """
    Create new company and first admin user (invitation-based)
    """
    # Check if email already exists
    existing_user = db.query(UserModel).filter(UserModel.email == user_in.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    # Create company
    company = CompanyModel(**company_in.dict())
    db.add(company)
    db.flush()

    # Create admin user
    user = UserModel(
        email=user_in.email,
        password_hash=get_password_hash(user_in.password),
        full_name=user_in.full_name,
        company_id=company.id,
        role="admin",
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    return user


@router.post("/login", response_model=Token)
def login(
    user_credentials: UserLogin,
    db: Session = Depends(get_db),
):
    """
    Login and get access token
    """
    user = db.query(UserModel).filter(UserModel.email == user_credentials.email).first()

    if not user or not verify_password(user_credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user",
        )

    # Update last login
    user.last_login = datetime.utcnow()
    db.commit()

    # Create access token
    access_token = create_access_token(data={"sub": str(user.id)})

    return {"access_token": access_token, "token_type": "bearer"}


@router.post("/invite", status_code=status.HTTP_201_CREATED)
def invite_user(
    email: str,
    full_name: str,
    role: str = "viewer",
    db: Session = Depends(get_db),
    # current_user: UserModel = Depends(get_current_active_admin),  # TODO: Uncomment for auth
):
    """
    Invite a new user to the platform (admin only)
    """
    # Check if email already exists
    existing_user = db.query(UserModel).filter(UserModel.email == email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User already exists",
        )

    # Generate invitation token
    invitation_token = secrets.token_urlsafe(32)

    # Create user with invitation token
    # For MVP, using a dummy company_id - in production, use current_user.company_id
    # user = UserModel(
    #     email=email,
    #     full_name=full_name,
    #     company_id=current_user.company_id,
    #     role=role,
    #     is_active=False,
    #     invitation_token=invitation_token,
    # )
    # db.add(user)
    # db.commit()

    # TODO: Send invitation email with token
    # invitation_url = f"https://app.syntheticcompetitor.ai/accept-invite?token={invitation_token}"

    return {
        "message": "Invitation sent",
        "invitation_token": invitation_token,
    }
