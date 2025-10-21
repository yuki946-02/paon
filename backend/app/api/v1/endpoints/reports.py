from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import uuid

from app.core.database import get_db
from app.api.dependencies import get_current_user
from app.models.user import User as UserModel
from app.models.report import Report as ReportModel
from app.schemas.report import Report

router = APIRouter()


@router.get("/", response_model=List[Report])
def list_reports(
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = 10,
):
    """List all reports for the current company"""
    reports = (
        db.query(ReportModel)
        .filter(ReportModel.company_id == current_user.company_id)
        .order_by(ReportModel.created_at.desc())
        .limit(limit)
        .all()
    )
    return reports


@router.get("/{report_id}", response_model=Report)
def get_report(
    report_id: uuid.UUID,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get a specific report"""
    report = db.query(ReportModel).filter(ReportModel.id == report_id).first()
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found",
        )

    if report.company_id != current_user.company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this report",
        )

    return report


@router.get("/week/{week}", response_model=Report)
def get_report_by_week(
    week: str,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get report for a specific week"""
    report = (
        db.query(ReportModel)
        .filter(
            ReportModel.company_id == current_user.company_id,
            ReportModel.week == week,
        )
        .first()
    )
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found for this week",
        )

    return report


@router.post("/generate", status_code=status.HTTP_202_ACCEPTED)
def generate_report(
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Manually trigger report generation"""
    # TODO: Trigger background job to generate report
    # from app.services.report_generator import generate_weekly_report
    # generate_weekly_report.delay(current_user.company_id)

    return {"message": "Report generation started"}
