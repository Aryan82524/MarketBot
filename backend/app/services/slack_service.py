"""Slack notification service via webhook."""

import logging
import json
import httpx
from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class SlackService:
    """Service for sending notifications to Slack via webhook."""

    def __init__(self):
        self.webhook_url = settings.SLACK_WEBHOOK_URL

    async def send_message(self, text: str, channel: str = "#marketing") -> bool:
        """
        Send a plain text message to Slack.

        Args:
            text: The message text to send.
            channel: Target channel (used in payload, webhook determines actual channel).

        Returns:
            True if message was sent successfully, False otherwise.
        """
        if not self.webhook_url:
            logger.warning("SLACK_WEBHOOK_URL not configured, skipping notification")
            return False

        try:
            payload = {
                "channel": channel,
                "text": text,
                "username": "MarketBot",
                "icon_emoji": ":robot_face:",
            }

            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.post(
                    self.webhook_url,
                    json=payload,
                    headers={"Content-Type": "application/json"},
                )

            if response.status_code == 200:
                logger.info("Slack message sent successfully")
                return True
            else:
                logger.error(f"Slack API error: {response.status_code} - {response.text}")
                return False

        except Exception as e:
            logger.error(f"Slack notification error: {str(e)}")
            return False

    async def send_report(self, report_data: dict) -> bool:
        """
        Send a formatted campaign report to Slack.

        Args:
            report_data: Dictionary containing report information.

        Returns:
            True if sent successfully, False otherwise.
        """
        if not self.webhook_url:
            logger.warning("SLACK_WEBHOOK_URL not configured, skipping report")
            return False

        try:
            blocks = [
                {
                    "type": "header",
                    "text": {
                        "type": "plain_text",
                        "text": f"📊 {report_data.get('title', 'Campaign Report')}",
                        "emoji": True,
                    },
                },
                {"type": "divider"},
                {
                    "type": "section",
                    "fields": [
                        {
                            "type": "mrkdwn",
                            "text": f"*Total Keywords:*\n{report_data.get('total_keywords', 0)}",
                        },
                        {
                            "type": "mrkdwn",
                            "text": f"*Total Briefs:*\n{report_data.get('total_briefs', 0)}",
                        },
                        {
                            "type": "mrkdwn",
                            "text": f"*Avg Difficulty:*\n{report_data.get('avg_difficulty_score', 0):.1f}/10",
                        },
                        {
                            "type": "mrkdwn",
                            "text": f"*Period:*\n{report_data.get('period', 'Last 7 days')}",
                        },
                    ],
                },
                {"type": "divider"},
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"*Summary:*\n{report_data.get('campaign_summary', 'No summary available.')}",
                    },
                },
            ]

            payload = {
                "channel": "#marketing",
                "username": "MarketBot",
                "icon_emoji": ":bar_chart:",
                "blocks": blocks,
            }

            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.post(
                    self.webhook_url,
                    json=payload,
                    headers={"Content-Type": "application/json"},
                )

            if response.status_code == 200:
                logger.info("Slack report sent successfully")
                return True
            else:
                logger.error(f"Slack report error: {response.status_code} - {response.text}")
                return False

        except Exception as e:
            logger.error(f"Slack report error: {str(e)}")
            return False

    async def send_error_alert(self, error_message: str, source: str = "Unknown") -> bool:
        """
        Send an error alert to Slack.

        Args:
            error_message: Description of the error.
            source: Source/component where error occurred.

        Returns:
            True if sent successfully, False otherwise.
        """
        text = f"🚨 *MarketBot Error Alert*\n*Source:* {source}\n*Error:* {error_message}"
        return await self.send_message(text)
