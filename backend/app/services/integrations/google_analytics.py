"""
Google Analytics 4 integration service
"""
from typing import Dict, Any, Optional
import httpx
from datetime import datetime, timedelta


class GoogleAnalyticsService:
    """Service for Google Analytics OAuth and data fetching"""

    OAUTH_URL = "https://oauth2.googleapis.com/token"
    API_BASE_URL = "https://analyticsdata.googleapis.com/v1beta"

    @staticmethod
    def get_authorization_url(client_id: str, redirect_uri: str, state: str) -> str:
        """Get Google OAuth authorization URL"""
        scopes = "https://www.googleapis.com/auth/analytics.readonly"
        params = {
            "response_type": "code",
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "scope": scopes,
            "state": state,
            "access_type": "offline",
            "prompt": "consent",
        }
        query_string = "&".join([f"{k}={v}" for k, v in params.items()])
        return f"https://accounts.google.com/o/oauth2/v2/auth?{query_string}"

    @staticmethod
    async def exchange_code_for_token(
        code: str, client_id: str, client_secret: str, redirect_uri: str
    ) -> Optional[Dict[str, Any]]:
        """Exchange authorization code for access token"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                GoogleAnalyticsService.OAUTH_URL,
                data={
                    "grant_type": "authorization_code",
                    "code": code,
                    "client_id": client_id,
                    "client_secret": client_secret,
                    "redirect_uri": redirect_uri,
                },
            )

            if response.status_code == 200:
                return response.json()
            return None

    @staticmethod
    async def refresh_access_token(
        refresh_token: str, client_id: str, client_secret: str
    ) -> Optional[Dict[str, Any]]:
        """Refresh an expired access token"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                GoogleAnalyticsService.OAUTH_URL,
                data={
                    "grant_type": "refresh_token",
                    "refresh_token": refresh_token,
                    "client_id": client_id,
                    "client_secret": client_secret,
                },
            )

            if response.status_code == 200:
                return response.json()
            return None

    @staticmethod
    async def run_report(
        property_id: str,
        access_token: str,
        metrics: list,
        dimensions: list,
        start_date: str,
        end_date: str,
    ) -> Optional[Dict[str, Any]]:
        """
        Run a GA4 report

        Args:
            property_id: GA4 property ID (format: properties/123456789)
            access_token: OAuth access token
            metrics: List of metric names (e.g., ['activeUsers', 'sessions'])
            dimensions: List of dimension names (e.g., ['date', 'pagePath'])
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
        """
        url = f"{GoogleAnalyticsService.API_BASE_URL}/{property_id}:runReport"

        body = {
            "dateRanges": [{"startDate": start_date, "endDate": end_date}],
            "metrics": [{"name": m} for m in metrics],
            "dimensions": [{"name": d} for d in dimensions],
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(
                url,
                json=body,
                headers={
                    "Authorization": f"Bearer {access_token}",
                    "Content-Type": "application/json",
                },
            )

            if response.status_code == 200:
                return response.json()
            return None

    @staticmethod
    async def fetch_mau_dau(
        property_id: str, access_token: str
    ) -> Optional[Dict[str, int]]:
        """Fetch Monthly Active Users (MAU) and Daily Active Users (DAU)"""
        today = datetime.now().date()
        thirty_days_ago = today - timedelta(days=30)

        # MAU
        mau_data = await GoogleAnalyticsService.run_report(
            property_id=property_id,
            access_token=access_token,
            metrics=["activeUsers"],
            dimensions=[],
            start_date=thirty_days_ago.strftime("%Y-%m-%d"),
            end_date=today.strftime("%Y-%m-%d"),
        )

        # DAU (yesterday)
        yesterday = today - timedelta(days=1)
        dau_data = await GoogleAnalyticsService.run_report(
            property_id=property_id,
            access_token=access_token,
            metrics=["activeUsers"],
            dimensions=[],
            start_date=yesterday.strftime("%Y-%m-%d"),
            end_date=yesterday.strftime("%Y-%m-%d"),
        )

        mau = 0
        dau = 0

        if mau_data and "rows" in mau_data:
            mau = int(mau_data["rows"][0]["metricValues"][0]["value"])

        if dau_data and "rows" in dau_data:
            dau = int(dau_data["rows"][0]["metricValues"][0]["value"])

        return {"mau": mau, "dau": dau}

    @staticmethod
    async def fetch_top_pages(
        property_id: str, access_token: str, limit: int = 10
    ) -> Optional[list]:
        """Fetch top pages by pageviews"""
        today = datetime.now().date()
        thirty_days_ago = today - timedelta(days=30)

        data = await GoogleAnalyticsService.run_report(
            property_id=property_id,
            access_token=access_token,
            metrics=["screenPageViews"],
            dimensions=["pagePath"],
            start_date=thirty_days_ago.strftime("%Y-%m-%d"),
            end_date=today.strftime("%Y-%m-%d"),
        )

        if not data or "rows" not in data:
            return []

        pages = []
        for row in data["rows"][:limit]:
            path = row["dimensionValues"][0]["value"]
            views = int(row["metricValues"][0]["value"])
            pages.append({"path": path, "views": views})

        return pages

    @staticmethod
    async def fetch_conversion_rate(
        property_id: str, access_token: str
    ) -> Optional[float]:
        """Fetch overall conversion rate"""
        today = datetime.now().date()
        thirty_days_ago = today - timedelta(days=30)

        data = await GoogleAnalyticsService.run_report(
            property_id=property_id,
            access_token=access_token,
            metrics=["conversions", "sessions"],
            dimensions=[],
            start_date=thirty_days_ago.strftime("%Y-%m-%d"),
            end_date=today.strftime("%Y-%m-%d"),
        )

        if not data or "rows" not in data:
            return 0.0

        row = data["rows"][0]
        conversions = float(row["metricValues"][0]["value"])
        sessions = float(row["metricValues"][1]["value"])

        if sessions > 0:
            return (conversions / sessions) * 100
        return 0.0

    @staticmethod
    async def sync_data(credentials: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main method to sync all Google Analytics data

        Args:
            credentials: Dict with access_token and property_id

        Returns:
            Normalized company data
        """
        access_token = credentials.get("access_token")
        property_id = credentials.get("property_id")

        if not access_token or not property_id:
            raise ValueError("Missing required credentials")

        # Ensure property_id is in correct format
        if not property_id.startswith("properties/"):
            property_id = f"properties/{property_id}"

        # Fetch all metrics
        mau_dau = await GoogleAnalyticsService.fetch_mau_dau(property_id, access_token)
        top_pages = await GoogleAnalyticsService.fetch_top_pages(property_id, access_token)
        conversion_rate = await GoogleAnalyticsService.fetch_conversion_rate(
            property_id, access_token
        )

        return {
            "data_type": "analytics",
            "period": datetime.now().strftime("%Y-%m"),
            "metrics": {
                "mau": mau_dau.get("mau", 0) if mau_dau else 0,
                "dau": mau_dau.get("dau", 0) if mau_dau else 0,
                "conversion_rate": conversion_rate or 0.0,
                "top_pages": top_pages or [],
            },
            "source": "google_analytics",
            "metadata": {
                "synced_at": datetime.utcnow().isoformat(),
                "property_id": property_id,
            },
        }
