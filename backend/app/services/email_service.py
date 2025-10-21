"""
Email service using SendGrid
"""
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, Attachment, FileContent, FileName, FileType, Disposition
import base64
from typing import List, Optional
from app.core.config import settings


class EmailService:
    """Service for sending emails via SendGrid"""

    @staticmethod
    def send_weekly_report(
        to_emails: List[str],
        company_name: str,
        week: str,
        year: int,
        max_threat_score: int,
        top_scenario_title: str,
        pdf_content: bytes,
        dashboard_url: str,
    ) -> bool:
        """
        Send weekly threat report email

        Args:
            to_emails: List of recipient email addresses
            company_name: Name of the company
            week: Week number (e.g., "43")
            year: Year
            max_threat_score: Highest threat score in the report
            top_scenario_title: Title of the top threat scenario
            pdf_content: PDF file content as bytes
            dashboard_url: URL to the dashboard

        Returns:
            True if sent successfully, False otherwise
        """
        subject = f"【週次脅威レポート】Week {week} - 脅威スコア {max_threat_score}/100"

        html_content = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <h2 style="color: #4f46e5; border-bottom: 2px solid #4f46e5; padding-bottom: 10px;">
                    週次脅威レポート - Week {week}, {year}
                </h2>

                <p>{company_name} 様</p>

                <p>今週の合成競合分析が完了しました。</p>

                <div style="background-color: #f3f4f6; padding: 20px; border-radius: 8px; margin: 20px 0;">
                    <h3 style="margin-top: 0; color: #1f2937;">今週のハイライト</h3>
                    <ul style="list-style: none; padding: 0;">
                        <li style="margin: 10px 0;">
                            <strong>最大脅威:</strong> {top_scenario_title}
                        </li>
                        <li style="margin: 10px 0;">
                            <strong>脅威スコア:</strong>
                            <span style="font-size: 24px; font-weight: bold; color: #dc2626;">
                                {max_threat_score}/100
                            </span>
                        </li>
                    </ul>
                </div>

                <p>詳細は添付のPDFレポートをご確認ください。</p>

                <p style="margin-top: 30px;">
                    <a href="{dashboard_url}"
                       style="background-color: #4f46e5; color: white; padding: 12px 24px;
                              text-decoration: none; border-radius: 6px; display: inline-block;">
                        ダッシュボードで閲覧
                    </a>
                </p>

                <hr style="border: none; border-top: 1px solid #e5e7eb; margin: 30px 0;">

                <p style="font-size: 14px; color: #6b7280;">
                    Synthetic Competitor Platform<br>
                    <a href="https://app.syntheticcompetitor.ai">https://app.syntheticcompetitor.ai</a>
                </p>

                <p style="font-size: 12px; color: #9ca3af;">
                    このメールに関するご質問:<br>
                    <a href="mailto:support@syntheticcompetitor.ai">support@syntheticcompetitor.ai</a>
                </p>
            </div>
        </body>
        </html>
        """

        # Create email message
        message = Mail(
            from_email=settings.SENDGRID_FROM_EMAIL,
            to_emails=to_emails,
            subject=subject,
            html_content=html_content,
        )

        # Attach PDF
        if pdf_content:
            encoded_file = base64.b64encode(pdf_content).decode()
            attachment = Attachment(
                FileContent(encoded_file),
                FileName(f"threat_report_week_{week}_{year}.pdf"),
                FileType("application/pdf"),
                Disposition("attachment"),
            )
            message.attachment = attachment

        try:
            sg = SendGridAPIClient(settings.SENDGRID_API_KEY)
            response = sg.send(message)
            return response.status_code in [200, 201, 202]
        except Exception as e:
            print(f"Error sending email: {e}")
            return False

    @staticmethod
    def send_invitation_email(
        to_email: str,
        inviter_name: str,
        company_name: str,
        invitation_url: str,
    ) -> bool:
        """
        Send invitation email to new user

        Args:
            to_email: Recipient email
            inviter_name: Name of person who sent the invitation
            company_name: Company name
            invitation_url: URL to accept invitation

        Returns:
            True if sent successfully
        """
        subject = f"You've been invited to {company_name} on Synthetic Competitor"

        html_content = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <h2 style="color: #4f46e5;">You've been invited!</h2>

                <p>{inviter_name} has invited you to join <strong>{company_name}</strong>
                   on Synthetic Competitor Platform.</p>

                <p style="margin-top: 30px;">
                    <a href="{invitation_url}"
                       style="background-color: #4f46e5; color: white; padding: 12px 24px;
                              text-decoration: none; border-radius: 6px; display: inline-block;">
                        Accept Invitation
                    </a>
                </p>

                <p style="margin-top: 30px; font-size: 14px; color: #6b7280;">
                    This invitation will expire in 7 days.
                </p>

                <hr style="border: none; border-top: 1px solid #e5e7eb; margin: 30px 0;">

                <p style="font-size: 12px; color: #9ca3af;">
                    Synthetic Competitor Platform - AI-powered competitive intelligence
                </p>
            </div>
        </body>
        </html>
        """

        message = Mail(
            from_email=settings.SENDGRID_FROM_EMAIL,
            to_emails=[to_email],
            subject=subject,
            html_content=html_content,
        )

        try:
            sg = SendGridAPIClient(settings.SENDGRID_API_KEY)
            response = sg.send(message)
            return response.status_code in [200, 201, 202]
        except Exception as e:
            print(f"Error sending invitation email: {e}")
            return False

    @staticmethod
    def send_integration_error_notification(
        to_emails: List[str],
        service_name: str,
        error_message: str,
    ) -> bool:
        """Send notification when integration fails"""
        subject = f"Integration Error: {service_name}"

        html_content = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <h2 style="color: #dc2626;">Integration Error</h2>

                <p>An error occurred while syncing data from <strong>{service_name}</strong>.</p>

                <div style="background-color: #fef2f2; border-left: 4px solid #dc2626; padding: 15px; margin: 20px 0;">
                    <strong>Error:</strong> {error_message}
                </div>

                <p>Please check your integration settings and reconnect if necessary.</p>

                <p style="margin-top: 30px;">
                    <a href="https://app.syntheticcompetitor.ai/settings/data-sources"
                       style="background-color: #4f46e5; color: white; padding: 12px 24px;
                              text-decoration: none; border-radius: 6px; display: inline-block;">
                        View Integration Settings
                    </a>
                </p>
            </div>
        </body>
        </html>
        """

        message = Mail(
            from_email=settings.SENDGRID_FROM_EMAIL,
            to_emails=to_emails,
            subject=subject,
            html_content=html_content,
        )

        try:
            sg = SendGridAPIClient(settings.SENDGRID_API_KEY)
            response = sg.send(message)
            return response.status_code in [200, 201, 202]
        except Exception as e:
            print(f"Error sending notification email: {e}")
            return False
