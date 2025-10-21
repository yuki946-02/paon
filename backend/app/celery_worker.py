"""
Celery worker configuration and tasks
"""
from celery import Celery
from celery.schedules import crontab
from app.core.config import settings
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import uuid

# Initialize Celery
celery_app = Celery(
    "synthetic_competitor",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Tokyo",
    enable_utc=True,
)

# Periodic task schedule
celery_app.conf.beat_schedule = {
    "generate-weekly-reports": {
        "task": "app.celery_worker.generate_all_weekly_reports",
        "schedule": crontab(hour=6, minute=0, day_of_week=0),  # Sunday 6:00 AM JST
    },
}


@celery_app.task(name="app.celery_worker.generate_weekly_report")
def generate_weekly_report(company_id: str):
    """
    Generate weekly report for a single company

    Args:
        company_id: UUID of the company
    """
    from app.core.database import SessionLocal
    from app.models.company import Company
    from app.models.company_data import CompanyData
    from app.models.synthetic_competitor import SyntheticCompetitor
    from app.models.attack_scenario import AttackScenario
    from app.models.report import Report
    from app.models.user import User
    from app.services.claude_ai import ClaudeAIService
    from app.services.report_generator import ReportGenerator
    from app.services.email_service import EmailService
    import json

    db = SessionLocal()

    try:
        company = db.query(Company).filter(Company.id == company_id).first()
        if not company:
            print(f"Company {company_id} not found")
            return

        # Get latest company data
        financial_data = (
            db.query(CompanyData)
            .filter(
                CompanyData.company_id == company_id,
                CompanyData.data_type == "financial",
            )
            .order_by(CompanyData.imported_at.desc())
            .first()
        )

        sales_data = (
            db.query(CompanyData)
            .filter(
                CompanyData.company_id == company_id, CompanyData.data_type == "sales"
            )
            .order_by(CompanyData.imported_at.desc())
            .first()
        )

        analytics_data = (
            db.query(CompanyData)
            .filter(
                CompanyData.company_id == company_id,
                CompanyData.data_type == "analytics",
            )
            .order_by(CompanyData.imported_at.desc())
            .first()
        )

        # Combine all company data
        company_data_combined = {
            "company_info": {
                "name": company.name,
                "industry": company.industry,
                "employee_count": company.employee_count,
                "annual_revenue": company.annual_revenue,
            },
            "financial": financial_data.metrics if financial_data else {},
            "sales": sales_data.metrics if sales_data else {},
            "analytics": analytics_data.metrics if analytics_data else {},
        }

        # Get or create synthetic competitor
        competitor = (
            db.query(SyntheticCompetitor)
            .filter(SyntheticCompetitor.company_id == company_id)
            .order_by(SyntheticCompetitor.created_at.desc())
            .first()
        )

        if not competitor:
            # Generate new synthetic competitor
            print(f"Generating synthetic competitor for {company.name}...")
            analysis = ClaudeAIService.analyze_company(company_data_combined)
            competitor_profile = ClaudeAIService.generate_synthetic_competitor(
                analysis, company_data_combined
            )

            competitor = SyntheticCompetitor(
                company_id=company_id,
                name=competitor_profile.get("competitor_profile", {}).get(
                    "name", "Synthetic Competitor"
                ),
                profile=competitor_profile,
            )
            db.add(competitor)
            db.commit()
            db.refresh(competitor)

        # Generate weekly scenarios
        print(f"Generating attack scenarios for {company.name}...")
        scenarios_data = ClaudeAIService.generate_weekly_scenarios(
            str(company_id), company_data_combined, competitor.profile
        )

        # Calculate week number
        today = datetime.now()
        week_num = today.isocalendar()[1]
        year = today.year
        week_str = f"{year}-W{week_num:02d}"

        # Save scenarios to database
        db_scenarios = []
        for scenario_data in scenarios_data:
            scenario = AttackScenario(
                company_id=company_id,
                competitor_id=competitor.id,
                week=week_str,
                attack_type=scenario_data.get("attack_type", "unknown"),
                title=scenario_data.get("title", "Untitled"),
                description=scenario_data.get("description", ""),
                content=scenario_data,
                threat_score=scenario_data.get("threat_score", 0),
                probability=scenario_data.get("probability", 0),
                impact=scenario_data.get("impact", 0),
            )
            db.add(scenario)
            db_scenarios.append(scenario_data)

        db.commit()

        # Generate reports
        print(f"Generating reports for {company.name}...")

        markdown_report = ReportGenerator.generate_markdown(
            company.name, week_str, year, db_scenarios, company_data_combined
        )

        html_report = ReportGenerator.generate_html(
            company.name, week_str, year, db_scenarios, company_data_combined
        )

        pdf_buffer = ReportGenerator.generate_pdf(
            company.name, week_str, year, db_scenarios, company_data_combined
        )

        # TODO: Upload PDF to S3 and get URL
        pdf_url = None  # For MVP, we'll attach directly to email

        # Save report to database
        report = Report(
            company_id=company_id,
            week=week_str,
            year=year,
            pdf_url=pdf_url,
            html_content=html_report,
            markdown_content=markdown_report,
            max_threat_score=max([s.get("threat_score", 0) for s in db_scenarios])
            if db_scenarios
            else 0,
        )
        db.add(report)
        db.commit()

        # Send email to all admin users
        admin_users = (
            db.query(User)
            .filter(User.company_id == company_id, User.is_active == True)
            .all()
        )

        to_emails = [user.email for user in admin_users]

        if to_emails and db_scenarios:
            print(f"Sending report email to {len(to_emails)} recipients...")
            EmailService.send_weekly_report(
                to_emails=to_emails,
                company_name=company.name,
                week=week_str,
                year=year,
                max_threat_score=report.max_threat_score,
                top_scenario_title=db_scenarios[0].get("title", "N/A"),
                pdf_content=pdf_buffer.read(),
                dashboard_url=f"https://app.syntheticcompetitor.ai/dashboard",
            )

        print(f"Weekly report generated successfully for {company.name}")

    except Exception as e:
        print(f"Error generating weekly report for company {company_id}: {e}")
        raise
    finally:
        db.close()


@celery_app.task(name="app.celery_worker.generate_all_weekly_reports")
def generate_all_weekly_reports():
    """Generate weekly reports for all active companies"""
    from app.core.database import SessionLocal
    from app.models.company import Company

    db = SessionLocal()

    try:
        companies = db.query(Company).all()
        print(f"Generating weekly reports for {len(companies)} companies...")

        for company in companies:
            # Queue individual report generation
            generate_weekly_report.delay(str(company.id))

        return f"Queued {len(companies)} report generation tasks"

    except Exception as e:
        print(f"Error queueing weekly reports: {e}")
        raise
    finally:
        db.close()


@celery_app.task(name="app.celery_worker.sync_integration_data")
def sync_integration_data(integration_id: str):
    """
    Sync data from an integration

    Args:
        integration_id: UUID of the integration
    """
    from app.core.database import SessionLocal
    from app.models.integration import Integration
    from app.models.company_data import CompanyData
    from app.services.integrations.salesforce import SalesforceService
    from app.services.integrations.quickbooks import QuickBooksService
    from app.services.integrations.google_analytics import GoogleAnalyticsService
    import asyncio

    db = SessionLocal()

    try:
        integration = db.query(Integration).filter(Integration.id == integration_id).first()
        if not integration:
            print(f"Integration {integration_id} not found")
            return

        print(f"Syncing data for {integration.service}...")

        # Sync based on service type
        company_data = None

        if integration.service == "salesforce":
            company_data = asyncio.run(
                SalesforceService.sync_data(integration.credentials)
            )
        elif integration.service == "quickbooks":
            company_data = asyncio.run(
                QuickBooksService.sync_data(integration.credentials)
            )
        elif integration.service == "google_analytics":
            company_data = asyncio.run(
                GoogleAnalyticsService.sync_data(integration.credentials)
            )

        if company_data:
            # Save to database
            data = CompanyData(
                company_id=integration.company_id,
                data_type=company_data["data_type"],
                period=company_data["period"],
                metrics=company_data["metrics"],
                source=company_data["source"],
                metadata=company_data.get("metadata"),
            )
            db.add(data)

            # Update integration status
            integration.status = "connected"
            integration.last_sync = datetime.utcnow()
            integration.error_message = None

            db.commit()
            print(f"Successfully synced {integration.service} data")
        else:
            integration.status = "error"
            integration.error_message = "Failed to sync data"
            db.commit()

    except Exception as e:
        print(f"Error syncing integration {integration_id}: {e}")
        integration.status = "error"
        integration.error_message = str(e)
        db.commit()
        raise
    finally:
        db.close()
