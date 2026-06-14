"""Email notification service via SendGrid."""

import logging
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, Email, To, Content, HtmlContent
from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class EmailService:
    """Service for sending emails via SendGrid."""

    def __init__(self):
        self.api_key = settings.SENDGRID_API_KEY
        self.from_email = settings.SENDGRID_FROM_EMAIL

    async def send_report_email(
        self,
        to_email: str,
        subject: str,
        html_content: str,
    ) -> bool:
        """
        Send an HTML campaign report email via SendGrid.

        Args:
            to_email: Recipient email address.
            subject: Email subject line.
            html_content: HTML body content.

        Returns:
            True if email was sent successfully, False otherwise.
        """
        if not self.api_key:
            logger.warning("SENDGRID_API_KEY not configured, skipping email")
            return False

        try:
            message = Mail(
                from_email=Email(self.from_email, "MarketBot"),
                to_emails=To(to_email),
                subject=subject,
                html_content=html_content,
            )

            sg = SendGridAPIClient(self.api_key)
            response = sg.send(message)

            if response.status_code in (200, 201, 202):
                logger.info(f"Email sent successfully to {to_email}")
                return True
            else:
                logger.error(f"SendGrid error: {response.status_code} - {response.body}")
                return False

        except Exception as e:
            logger.error(f"Email send error: {str(e)}")
            return False

    def build_report_html(self, report_data: dict) -> str:
        """
        Build an HTML email template for a campaign report.

        Args:
            report_data: Dictionary containing report information.

        Returns:
            Rendered HTML string.
        """
        top_keywords_html = ""
        for kw in report_data.get("top_keywords", []):
            top_keywords_html += f"<li style='padding: 4px 0; color: #e2e8f0;'>{kw}</li>"

        briefs_by_intent_html = ""
        for intent, count in report_data.get("briefs_by_intent", {}).items():
            briefs_by_intent_html += f"""
            <div style="display: inline-block; margin: 4px 8px 4px 0; padding: 6px 14px;
                        background: #2d3748; border-radius: 20px; color: #a0aec0; font-size: 13px;">
                {intent}: <strong style="color: #63b3ed;">{count}</strong>
            </div>"""

        html = f"""
        <!DOCTYPE html>
        <html>
        <head><meta charset="utf-8"></head>
        <body style="margin: 0; padding: 0; background-color: #0f1117; font-family: 'Segoe UI', Arial, sans-serif;">
            <div style="max-width: 600px; margin: 0 auto; padding: 24px;">
                <!-- Header -->
                <div style="text-align: center; padding: 32px 0; border-bottom: 1px solid #2d3748;">
                    <h1 style="margin: 0; color: #63b3ed; font-size: 28px; font-weight: 700;">
                        📊 MarketBot Campaign Report
                    </h1>
                    <p style="margin: 8px 0 0; color: #718096; font-size: 14px;">
                        {report_data.get('period', 'Weekly Report')}
                    </p>
                </div>

                <!-- Stats Grid -->
                <div style="padding: 24px 0;">
                    <table style="width: 100%; border-collapse: collapse;">
                        <tr>
                            <td style="width: 50%; padding: 12px; text-align: center;
                                       background: #1a202c; border-radius: 8px;">
                                <div style="color: #63b3ed; font-size: 32px; font-weight: 700;">
                                    {report_data.get('total_keywords', 0)}
                                </div>
                                <div style="color: #a0aec0; font-size: 12px; text-transform: uppercase; letter-spacing: 1px;">
                                    Keywords Analyzed
                                </div>
                            </td>
                            <td style="width: 8px;"></td>
                            <td style="width: 50%; padding: 12px; text-align: center;
                                       background: #1a202c; border-radius: 8px;">
                                <div style="color: #68d391; font-size: 32px; font-weight: 700;">
                                    {report_data.get('total_briefs', 0)}
                                </div>
                                <div style="color: #a0aec0; font-size: 12px; text-transform: uppercase; letter-spacing: 1px;">
                                    Briefs Generated
                                </div>
                            </td>
                        </tr>
                        <tr><td colspan="3" style="height: 8px;"></td></tr>
                        <tr>
                            <td colspan="3" style="padding: 12px; text-align: center;
                                                   background: #1a202c; border-radius: 8px;">
                                <div style="color: #fbb6ce; font-size: 32px; font-weight: 700;">
                                    {report_data.get('avg_difficulty_score', 0):.1f}/10
                                </div>
                                <div style="color: #a0aec0; font-size: 12px; text-transform: uppercase; letter-spacing: 1px;">
                                    Avg Difficulty Score
                                </div>
                            </td>
                        </tr>
                    </table>
                </div>

                <!-- Briefs by Intent -->
                <div style="padding: 16px 0;">
                    <h3 style="color: #e2e8f0; font-size: 16px; margin: 0 0 12px;">Briefs by Intent</h3>
                    {briefs_by_intent_html}
                </div>

                <!-- Top Keywords -->
                <div style="padding: 16px 0; border-top: 1px solid #2d3748;">
                    <h3 style="color: #e2e8f0; font-size: 16px; margin: 0 0 12px;">Top Keywords</h3>
                    <ul style="margin: 0; padding-left: 20px;">
                        {top_keywords_html}
                    </ul>
                </div>

                <!-- Summary -->
                <div style="padding: 16px 0; border-top: 1px solid #2d3748;">
                    <h3 style="color: #e2e8f0; font-size: 16px; margin: 0 0 12px;">Campaign Summary</h3>
                    <p style="color: #cbd5e0; line-height: 1.6; margin: 0;">
                        {report_data.get('campaign_summary', 'No summary available.')}
                    </p>
                </div>

                <!-- Footer -->
                <div style="text-align: center; padding: 24px 0; border-top: 1px solid #2d3748;">
                    <p style="margin: 0; color: #4a5568; font-size: 12px;">
                        Generated by MarketBot — Autonomous AI Marketing Automation
                    </p>
                </div>
            </div>
        </body>
        </html>
        """
        return html
