"""
Salesforce integration service
"""
from typing import Dict, Any, Optional
import httpx
from datetime import datetime


class SalesforceService:
    """Service for Salesforce OAuth and data fetching"""

    BASE_URL = "https://login.salesforce.com"
    API_VERSION = "v58.0"

    @staticmethod
    def get_authorization_url(client_id: str, redirect_uri: str, state: str) -> str:
        """Get Salesforce OAuth authorization URL"""
        params = {
            "response_type": "code",
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "state": state,
        }
        query_string = "&".join([f"{k}={v}" for k, v in params.items()])
        return f"{SalesforceService.BASE_URL}/services/oauth2/authorize?{query_string}"

    @staticmethod
    async def exchange_code_for_token(
        code: str, client_id: str, client_secret: str, redirect_uri: str
    ) -> Optional[Dict[str, Any]]:
        """Exchange authorization code for access token"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{SalesforceService.BASE_URL}/services/oauth2/token",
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
                f"{SalesforceService.BASE_URL}/services/oauth2/token",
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
    async def fetch_opportunities(
        instance_url: str, access_token: str
    ) -> Optional[Dict[str, Any]]:
        """
        Fetch opportunity pipeline data from Salesforce

        Returns: Dict with opportunities including:
        - Amount
        - Stage
        - Probability
        """
        query = """
        SELECT Id, Name, Amount, StageName, Probability, CloseDate
        FROM Opportunity
        WHERE IsClosed = false
        ORDER BY Amount DESC
        """

        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{instance_url}/services/data/{SalesforceService.API_VERSION}/query",
                params={"q": query},
                headers={"Authorization": f"Bearer {access_token}"},
            )

            if response.status_code == 200:
                return response.json()
            return None

    @staticmethod
    async def fetch_accounts(
        instance_url: str, access_token: str
    ) -> Optional[Dict[str, Any]]:
        """Fetch account data (customer count)"""
        query = "SELECT COUNT(Id) total FROM Account WHERE IsActive__c = true"

        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{instance_url}/services/data/{SalesforceService.API_VERSION}/query",
                params={"q": query},
                headers={"Authorization": f"Bearer {access_token}"},
            )

            if response.status_code == 200:
                return response.json()
            return None

    @staticmethod
    async def fetch_churned_accounts(
        instance_url: str, access_token: str
    ) -> Optional[Dict[str, Any]]:
        """Fetch churned account count"""
        # This assumes a custom field ChurnDate__c exists
        query = """
        SELECT COUNT(Id) total
        FROM Account
        WHERE ChurnDate__c >= LAST_N_MONTHS:12
        """

        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{instance_url}/services/data/{SalesforceService.API_VERSION}/query",
                params={"q": query},
                headers={"Authorization": f"Bearer {access_token}"},
            )

            if response.status_code == 200:
                return response.json()
            return None

    @staticmethod
    async def sync_data(credentials: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main method to sync all Salesforce data

        Args:
            credentials: Dict with access_token and instance_url

        Returns:
            Normalized company data
        """
        access_token = credentials.get("access_token")
        instance_url = credentials.get("instance_url")

        if not access_token or not instance_url:
            raise ValueError("Missing required credentials")

        # Fetch all data
        opportunities = await SalesforceService.fetch_opportunities(
            instance_url, access_token
        )
        accounts = await SalesforceService.fetch_accounts(instance_url, access_token)
        churned = await SalesforceService.fetch_churned_accounts(
            instance_url, access_token
        )

        # Calculate pipeline metrics
        total_pipeline = 0
        weighted_pipeline = 0

        if opportunities and "records" in opportunities:
            for opp in opportunities["records"]:
                amount = opp.get("Amount", 0) or 0
                probability = opp.get("Probability", 0) or 0
                total_pipeline += amount
                weighted_pipeline += amount * (probability / 100)

        return {
            "data_type": "sales",
            "period": datetime.now().strftime("%Y-%m"),
            "metrics": {
                "total_pipeline": total_pipeline,
                "weighted_pipeline": weighted_pipeline,
                "active_accounts": accounts.get("records", [{}])[0].get("total", 0)
                if accounts
                else 0,
                "churned_accounts_12m": churned.get("records", [{}])[0].get("total", 0)
                if churned
                else 0,
            },
            "source": "salesforce",
            "metadata": {
                "synced_at": datetime.utcnow().isoformat(),
                "opportunity_count": len(opportunities.get("records", []))
                if opportunities
                else 0,
            },
        }
