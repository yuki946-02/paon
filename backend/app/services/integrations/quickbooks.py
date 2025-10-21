"""
QuickBooks integration service
"""
from typing import Dict, Any, Optional
import httpx
from datetime import datetime, date
from dateutil.relativedelta import relativedelta


class QuickBooksService:
    """Service for QuickBooks OAuth and data fetching"""

    BASE_URL = "https://oauth.platform.intuit.com/oauth2/v1"
    API_BASE_URL = "https://quickbooks.api.intuit.com/v3"

    @staticmethod
    def get_authorization_url(client_id: str, redirect_uri: str, state: str) -> str:
        """Get QuickBooks OAuth authorization URL"""
        params = {
            "response_type": "code",
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "scope": "com.intuit.quickbooks.accounting",
            "state": state,
        }
        query_string = "&".join([f"{k}={v}" for k, v in params.items()])
        return f"https://appcenter.intuit.com/connect/oauth2?{query_string}"

    @staticmethod
    async def exchange_code_for_token(
        code: str, client_id: str, client_secret: str, redirect_uri: str
    ) -> Optional[Dict[str, Any]]:
        """Exchange authorization code for access token"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{QuickBooksService.BASE_URL}/tokens/bearer",
                data={
                    "grant_type": "authorization_code",
                    "code": code,
                    "redirect_uri": redirect_uri,
                },
                auth=(client_id, client_secret),
                headers={"Content-Type": "application/x-www-form-urlencoded"},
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
                f"{QuickBooksService.BASE_URL}/tokens/bearer",
                data={
                    "grant_type": "refresh_token",
                    "refresh_token": refresh_token,
                },
                auth=(client_id, client_secret),
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            )

            if response.status_code == 200:
                return response.json()
            return None

    @staticmethod
    async def fetch_profit_loss(
        realm_id: str, access_token: str, start_date: str, end_date: str
    ) -> Optional[Dict[str, Any]]:
        """
        Fetch Profit & Loss statement

        Args:
            realm_id: QuickBooks company ID
            access_token: OAuth access token
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
        """
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{QuickBooksService.API_BASE_URL}/company/{realm_id}/reports/ProfitAndLoss",
                params={
                    "start_date": start_date,
                    "end_date": end_date,
                    "accounting_method": "Accrual",
                },
                headers={
                    "Authorization": f"Bearer {access_token}",
                    "Accept": "application/json",
                },
            )

            if response.status_code == 200:
                return response.json()
            return None

    @staticmethod
    async def fetch_revenue_by_product(
        realm_id: str, access_token: str, start_date: str, end_date: str
    ) -> Optional[Dict[str, Any]]:
        """Fetch revenue broken down by product/service"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{QuickBooksService.API_BASE_URL}/company/{realm_id}/reports/ProfitAndLossDetail",
                params={
                    "start_date": start_date,
                    "end_date": end_date,
                    "accounting_method": "Accrual",
                    "group_by": "Item",
                },
                headers={
                    "Authorization": f"Bearer {access_token}",
                    "Accept": "application/json",
                },
            )

            if response.status_code == 200:
                return response.json()
            return None

    @staticmethod
    def parse_profit_loss(pl_data: Dict[str, Any]) -> Dict[str, Any]:
        """Parse P&L data into simplified metrics"""
        metrics = {
            "revenue": 0,
            "cost_of_goods_sold": 0,
            "gross_profit": 0,
            "operating_expenses": 0,
            "operating_profit": 0,
            "net_income": 0,
            "gross_margin": 0,
        }

        if not pl_data or "Rows" not in pl_data:
            return metrics

        rows = pl_data.get("Rows", {}).get("Row", [])

        for row in rows:
            row_type = row.get("type")
            if row_type == "Section":
                header = row.get("Header", {}).get("ColData", [{}])[0].get("value", "")
                summary = row.get("Summary", {}).get("ColData", [])

                if len(summary) > 1:
                    value = float(summary[1].get("value", "0") or 0)

                    if "Total Income" in header or "Total Revenue" in header:
                        metrics["revenue"] = value
                    elif "Cost of Goods Sold" in header:
                        metrics["cost_of_goods_sold"] = abs(value)
                    elif "Gross Profit" in header:
                        metrics["gross_profit"] = value
                    elif "Total Expenses" in header or "Operating Expenses" in header:
                        metrics["operating_expenses"] = abs(value)
                    elif "Net Income" in header or "Net Profit" in header:
                        metrics["net_income"] = value

        # Calculate derived metrics
        if metrics["revenue"] > 0:
            metrics["gross_margin"] = metrics["gross_profit"] / metrics["revenue"]
            metrics["operating_profit"] = (
                metrics["gross_profit"] - metrics["operating_expenses"]
            )

        return metrics

    @staticmethod
    async def sync_data(credentials: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main method to sync all QuickBooks data

        Args:
            credentials: Dict with access_token and realm_id

        Returns:
            Normalized company data
        """
        access_token = credentials.get("access_token")
        realm_id = credentials.get("realm_id")

        if not access_token or not realm_id:
            raise ValueError("Missing required credentials")

        # Get current month date range
        today = date.today()
        start_of_month = today.replace(day=1)
        end_of_month = (start_of_month + relativedelta(months=1)) - relativedelta(days=1)

        start_date = start_of_month.strftime("%Y-%m-%d")
        end_date = end_of_month.strftime("%Y-%m-%d")

        # Fetch P&L
        pl_data = await QuickBooksService.fetch_profit_loss(
            realm_id, access_token, start_date, end_date
        )

        metrics = QuickBooksService.parse_profit_loss(pl_data)

        return {
            "data_type": "financial",
            "period": start_of_month.strftime("%Y-%m"),
            "metrics": metrics,
            "source": "quickbooks",
            "metadata": {
                "synced_at": datetime.utcnow().isoformat(),
                "start_date": start_date,
                "end_date": end_date,
            },
        }
