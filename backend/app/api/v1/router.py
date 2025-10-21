from fastapi import APIRouter
from app.api.v1.endpoints import auth, integrations, scenarios, reports, company, users

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(company.router, prefix="/company", tags=["Company"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(integrations.router, prefix="/integrations", tags=["Integrations"])
api_router.include_router(scenarios.router, prefix="/scenarios", tags=["Attack Scenarios"])
api_router.include_router(reports.router, prefix="/reports", tags=["Reports"])
