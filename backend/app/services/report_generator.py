"""
Weekly report generation service
"""
from typing import Dict, Any, List
from datetime import datetime
import json
from io import BytesIO
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT


class ReportGenerator:
    """Generate weekly threat reports in various formats"""

    @staticmethod
    def generate_markdown(
        company_name: str,
        week: str,
        year: int,
        scenarios: List[Dict[str, Any]],
        company_data: Dict[str, Any],
    ) -> str:
        """Generate Markdown report"""
        max_threat = max([s.get("threat_score", 0) for s in scenarios]) if scenarios else 0

        top_scenario = scenarios[0] if scenarios else None
        top_title = top_scenario.get("title", "N/A") if top_scenario else "N/A"
        top_score = top_scenario.get("threat_score", 0) if top_scenario else 0

        md = f"""# Synthetic Competitor Weekly Threat Report
## Week {week}, {year}

---

## Executive Summary

This week's maximum threat score: **{max_threat}/100**

Top threat: **{top_title}** (Score: {top_score})

---

## Threat Overview

Total scenarios detected: {len(scenarios)}

"""

        # Threat breakdown
        critical = sum(1 for s in scenarios if s.get("threat_score", 0) >= 80)
        high = sum(
            1 for s in scenarios if 60 <= s.get("threat_score", 0) < 80
        )
        medium = sum(1 for s in scenarios if s.get("threat_score", 0) < 60)

        md += f"""- Critical (80-100): {critical} scenarios
- High (60-79): {high} scenarios
- Medium (40-59): {medium} scenarios

---

## Top 3 Threat Scenarios

"""

        for i, scenario in enumerate(scenarios[:3], 1):
            threat_score = scenario.get("threat_score", 0)
            emoji = "🔴" if threat_score >= 80 else "🟡" if threat_score >= 60 else "🟢"

            md += f"""### {emoji} Scenario {i}: {scenario.get('title', 'Untitled')}

**Threat Score:** {threat_score}/100
**Impact:** {scenario.get('impact', 0)} | **Probability:** {scenario.get('probability', 0)}%

#### Attack Description
{scenario.get('description', 'No description available')}

"""

            # Impact analysis
            impact = scenario.get("content", {}).get("impact_analysis", {})
            if impact:
                md += f"""#### Expected Impact
- Customer Loss: {impact.get('customer_loss', 'N/A')}
- Revenue Impact: {impact.get('revenue_impact', 'N/A')}
- Market Share Change: {impact.get('market_share_change', 'N/A')}

"""

            # Countermeasures
            countermeasures = scenario.get("content", {}).get("countermeasures", [])
            if countermeasures:
                md += "#### Recommended Countermeasures\n\n"
                for j, cm in enumerate(countermeasures[:3], 1):
                    if isinstance(cm, dict):
                        md += f"{j}. **{cm.get('strategy', 'Unknown')}**\n"
                        md += f"   - Cost: {cm.get('cost', 'N/A')}\n"
                        md += f"   - Effectiveness: {cm.get('effectiveness', 'N/A')}\n"
                        md += f"   - Implementation Time: {cm.get('implementation_time', 'N/A')}\n\n"

            md += "---\n\n"

        # Data status
        md += """## Data Update Status

"""
        financial_data = company_data.get("financial", {})
        sales_data = company_data.get("sales", {})
        analytics_data = company_data.get("analytics", {})

        md += f"""- Financial Data: {financial_data.get('period', 'N/A')}
- Sales Data: {sales_data.get('period', 'N/A')}
- Analytics Data: {analytics_data.get('period', 'N/A')}

---

**Next Report:** {datetime.now().strftime('%Y-%m-%d')} (Sunday)

Generated with [Synthetic Competitor Platform](https://syntheticcompetitor.ai)
"""

        return md

    @staticmethod
    def generate_html(
        company_name: str,
        week: str,
        year: int,
        scenarios: List[Dict[str, Any]],
        company_data: Dict[str, Any],
    ) -> str:
        """Generate HTML report"""
        md_content = ReportGenerator.generate_markdown(
            company_name, week, year, scenarios, company_data
        )

        # Simple markdown to HTML conversion (for MVP)
        html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Weekly Threat Report - Week {week}, {year}</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            line-height: 1.6;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            color: #333;
        }}
        h1 {{ color: #1a1a1a; border-bottom: 3px solid #4f46e5; padding-bottom: 10px; }}
        h2 {{ color: #4f46e5; margin-top: 30px; }}
        h3 {{ color: #6366f1; }}
        .threat-score {{
            font-size: 48px;
            font-weight: bold;
            color: #dc2626;
            text-align: center;
            margin: 20px 0;
        }}
        .scenario {{
            background: #f9fafb;
            border-left: 4px solid #6366f1;
            padding: 20px;
            margin: 20px 0;
            border-radius: 4px;
        }}
        .critical {{ border-left-color: #dc2626; }}
        .high {{ border-left-color: #f59e0b; }}
        .medium {{ border-left-color: #10b981; }}
        hr {{ border: none; border-top: 1px solid #e5e7eb; margin: 30px 0; }}
    </style>
</head>
<body>
    <pre style="white-space: pre-wrap; font-family: inherit;">{md_content}</pre>
</body>
</html>
"""
        return html

    @staticmethod
    def generate_pdf(
        company_name: str,
        week: str,
        year: int,
        scenarios: List[Dict[str, Any]],
        company_data: Dict[str, Any],
    ) -> BytesIO:
        """Generate PDF report"""
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        story = []
        styles = getSampleStyleSheet()

        # Custom styles
        title_style = ParagraphStyle(
            "CustomTitle",
            parent=styles["Heading1"],
            fontSize=24,
            textColor=colors.HexColor("#1a1a1a"),
            spaceAfter=30,
            alignment=TA_CENTER,
        )

        heading_style = ParagraphStyle(
            "CustomHeading",
            parent=styles["Heading2"],
            fontSize=16,
            textColor=colors.HexColor("#4f46e5"),
            spaceBefore=20,
            spaceAfter=10,
        )

        # Title
        story.append(Paragraph("Synthetic Competitor", title_style))
        story.append(Paragraph("Weekly Threat Report", title_style))
        story.append(Paragraph(f"Week {week}, {year}", styles["Normal"]))
        story.append(Spacer(1, 0.5 * inch))

        # Executive Summary
        max_threat = max([s.get("threat_score", 0) for s in scenarios]) if scenarios else 0
        story.append(Paragraph("Executive Summary", heading_style))
        story.append(Paragraph(f"<b>Maximum Threat Score: {max_threat}/100</b>", styles["Normal"]))

        if scenarios:
            top_scenario = scenarios[0]
            story.append(
                Paragraph(
                    f"Top Threat: {top_scenario.get('title', 'N/A')} "
                    f"(Score: {top_scenario.get('threat_score', 0)})",
                    styles["Normal"],
                )
            )

        story.append(Spacer(1, 0.3 * inch))

        # Top Scenarios
        story.append(Paragraph("Top 3 Threat Scenarios", heading_style))

        for i, scenario in enumerate(scenarios[:3], 1):
            threat_score = scenario.get("threat_score", 0)
            emoji = "●" if threat_score >= 80 else "◐" if threat_score >= 60 else "○"

            story.append(
                Paragraph(
                    f"{emoji} <b>Scenario {i}: {scenario.get('title', 'Untitled')}</b>",
                    styles["Heading3"],
                )
            )
            story.append(
                Paragraph(
                    f"Threat Score: {threat_score}/100 | "
                    f"Impact: {scenario.get('impact', 0)} | "
                    f"Probability: {scenario.get('probability', 0)}%",
                    styles["Normal"],
                )
            )
            story.append(Spacer(1, 0.1 * inch))
            story.append(Paragraph(scenario.get("description", "No description"), styles["Normal"]))
            story.append(Spacer(1, 0.2 * inch))

        # Build PDF
        doc.build(story)
        buffer.seek(0)
        return buffer
