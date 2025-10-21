"""
Claude AI service for generating synthetic competitor profiles and attack scenarios
"""
from anthropic import Anthropic
from typing import Dict, Any, List
import json
from app.core.config import settings

client = Anthropic(api_key=settings.CLAUDE_API_KEY)


class ClaudeAIService:
    """Service for interacting with Claude AI"""

    @staticmethod
    def analyze_company(company_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze company data to identify strengths and weaknesses

        Args:
            company_data: Dictionary containing company financial, customer, and product data

        Returns:
            Dictionary with analysis results
        """
        prompt = f"""
        Analyze the following company data and provide a detailed analysis:

        Company Data:
        {json.dumps(company_data, indent=2)}

        Please provide:
        1. Key strengths (top 5)
        2. Key weaknesses (top 5)
        3. Strategic vulnerabilities
        4. Competitive advantages

        Format your response as JSON with the following structure:
        {{
            "strengths": ["strength 1", "strength 2", ...],
            "weaknesses": ["weakness 1", "weakness 2", ...],
            "vulnerabilities": [
                {{
                    "type": "vulnerability type",
                    "description": "detailed description",
                    "attack_difficulty": 1-10,
                    "potential_impact": 1-10
                }}
            ],
            "competitive_advantages": ["advantage 1", "advantage 2", ...]
        }}
        """

        message = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=4096,
            messages=[{"role": "user", "content": prompt}],
        )

        try:
            response_text = message.content[0].text
            # Extract JSON from response
            start_idx = response_text.find("{")
            end_idx = response_text.rfind("}") + 1
            json_str = response_text[start_idx:end_idx]
            return json.loads(json_str)
        except Exception as e:
            print(f"Error parsing Claude response: {e}")
            return {}

    @staticmethod
    def generate_synthetic_competitor(
        company_analysis: Dict[str, Any], company_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate a synthetic competitor profile based on company vulnerabilities

        Args:
            company_analysis: Result from analyze_company()
            company_data: Original company data

        Returns:
            Synthetic competitor profile
        """
        prompt = f"""
        Based on the following company analysis and vulnerabilities, design a synthetic competitor
        that would pose the greatest threat to this company.

        Company Analysis:
        {json.dumps(company_analysis, indent=2)}

        Company Data:
        {json.dumps(company_data, indent=2)}

        Create a realistic competitor profile that:
        1. Specifically targets the identified vulnerabilities
        2. Has realistic funding, team size, and capabilities
        3. Has a clear competitive strategy
        4. Represents a credible threat within 18-24 months

        Format your response as JSON:
        {{
            "competitor_profile": {{
                "name": "Company Name",
                "type": "Startup/Enterprise/etc",
                "funding": "$XX M Series X",
                "team_size": "XX engineers",
                "core_competency": "main strength",
                "advantage": "key competitive advantage"
            }},
            "attack_strategy": {{
                "primary_vector": "main attack approach",
                "target_segment": "target customer segment",
                "timeline": "estimated timeline",
                "key_tactics": ["tactic 1", "tactic 2", ...]
            }},
            "threat_assessment": {{
                "probability": 0-100,
                "impact": 0-100,
                "overall_score": 0-100
            }}
        }}
        """

        message = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=4096,
            messages=[{"role": "user", "content": prompt}],
        )

        try:
            response_text = message.content[0].text
            start_idx = response_text.find("{")
            end_idx = response_text.rfind("}") + 1
            json_str = response_text[start_idx:end_idx]
            return json.loads(json_str)
        except Exception as e:
            print(f"Error parsing Claude response: {e}")
            return {}

    @staticmethod
    def generate_attack_scenario(
        competitor_profile: Dict[str, Any],
        company_data: Dict[str, Any],
        attack_type: str,
        timeframe: str = "next_6_months",
    ) -> Dict[str, Any]:
        """
        Generate a specific attack scenario

        Args:
            competitor_profile: Synthetic competitor profile
            company_data: Current company data
            attack_type: One of: pricing, product, market, channel, talent
            timeframe: Time horizon for the attack

        Returns:
            Detailed attack scenario
        """
        attack_type_prompts = {
            "pricing": "Design a pricing-based attack strategy (e.g., freemium, aggressive discounting, new pricing model)",
            "product": "Design a product innovation attack (e.g., disruptive new features, different technology approach)",
            "market": "Design a market segmentation attack (e.g., targeting underserved niches, geographic expansion)",
            "channel": "Design a channel disruption attack (e.g., direct-to-consumer, marketplace model, new distribution)",
            "talent": "Design a talent acquisition attack (e.g., key employee poaching, compensation strategy)",
        }

        prompt = f"""
        Create a detailed attack scenario for a synthetic competitor.

        Competitor Profile:
        {json.dumps(competitor_profile, indent=2)}

        Target Company Data:
        {json.dumps(company_data, indent=2)}

        Attack Type: {attack_type}
        {attack_type_prompts.get(attack_type, "")}

        Timeframe: {timeframe}

        Provide a detailed scenario including:
        1. Specific attack strategy
        2. Timeline and execution steps
        3. Expected impact on target company (revenue, market share, customers)
        4. Countermeasures the target company could take
        5. Risk assessment

        Format as JSON:
        {{
            "scenario_id": "unique-id",
            "attack_type": "{attack_type}",
            "title": "Brief scenario title",
            "description": "Detailed description of the attack",
            "execution_steps": [
                {{
                    "month": 0,
                    "action": "description",
                    "expected_outcome": "outcome"
                }}
            ],
            "impact_analysis": {{
                "customer_loss": "percentage or number",
                "revenue_impact": "currency amount or percentage",
                "market_share_change": "percentage points",
                "timeline_to_impact": "months"
            }},
            "countermeasures": [
                {{
                    "strategy": "countermeasure description",
                    "cost": "estimated cost",
                    "effectiveness": "high/medium/low",
                    "implementation_time": "months"
                }}
            ],
            "threat_score": 0-100,
            "probability": 0-100,
            "impact": 0-100
        }}
        """

        message = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=8192,
            messages=[{"role": "user", "content": prompt}],
        )

        try:
            response_text = message.content[0].text
            start_idx = response_text.find("{")
            end_idx = response_text.rfind("}") + 1
            json_str = response_text[start_idx:end_idx]
            scenario = json.loads(json_str)

            # Ensure all required fields are present
            if "threat_score" not in scenario:
                scenario["threat_score"] = min(
                    100, (scenario.get("probability", 50) + scenario.get("impact", 50)) // 2
                )

            return scenario
        except Exception as e:
            print(f"Error parsing Claude response: {e}")
            return {}

    @staticmethod
    def generate_weekly_scenarios(
        company_id: str, company_data: Dict[str, Any], competitor_profile: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Generate top 3 attack scenarios for the week

        Args:
            company_id: Company UUID
            company_data: Latest company data
            competitor_profile: Synthetic competitor profile

        Returns:
            List of top 3 scenarios sorted by threat score
        """
        attack_types = ["pricing", "product", "market", "channel", "talent"]
        scenarios = []

        for attack_type in attack_types:
            scenario = ClaudeAIService.generate_attack_scenario(
                competitor_profile, company_data, attack_type
            )
            if scenario:
                scenarios.append(scenario)

        # Sort by threat score and return top 3
        scenarios.sort(key=lambda x: x.get("threat_score", 0), reverse=True)
        return scenarios[:3]
