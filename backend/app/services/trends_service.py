"""Google Trends service using PyTrends."""

import logging
from typing import Optional
from pytrends.request import TrendReq

logger = logging.getLogger(__name__)


class TrendsService:
    """Service for fetching trending keywords from Google Trends."""

    def __init__(self):
        self.pytrends = TrendReq(hl="en-US", tz=360)

    def get_rising_queries(self, topic: str, timeframe: str = "today 3-m", geo: str = "US") -> list[dict]:
        """
        Fetch rising queries for a given topic from Google Trends.

        Args:
            topic: The topic to search for trending keywords.
            timeframe: Time range for trends data (default: last 3 months).
            geo: Geographic region (default: US).

        Returns:
            List of dictionaries with keyword and rise value.
        """
        try:
            self.pytrends.build_payload([topic], timeframe=timeframe, geo=geo)
            related_queries = self.pytrends.related_queries()

            rising = []

            if topic in related_queries and related_queries[topic].get("rising") is not None:
                rising_df = related_queries[topic]["rising"]
                for _, row in rising_df.iterrows():
                    rising.append({
                        "keyword": row.get("query", ""),
                        "value": int(row.get("value", 0)) if str(row.get("value", "")).isdigit() else 0,
                        "type": "rising",
                    })

            if topic in related_queries and related_queries[topic].get("top") is not None:
                top_df = related_queries[topic]["top"]
                for _, row in top_df.iterrows():
                    rising.append({
                        "keyword": row.get("query", ""),
                        "value": int(row.get("value", 0)),
                        "type": "top",
                    })

            logger.info(f"Google Trends returned {len(rising)} queries for '{topic}'")
            return rising

        except Exception as e:
            logger.error(f"Google Trends error for '{topic}': {str(e)}")
            return []

    def get_interest_over_time(self, keywords: list[str], timeframe: str = "today 3-m") -> Optional[dict]:
        """
        Fetch interest over time for given keywords.

        Args:
            keywords: List of keywords (max 5).
            timeframe: Time range for trends data.

        Returns:
            Dictionary with date-indexed interest data, or None on error.
        """
        try:
            keywords_batch = keywords[:5]  # PyTrends allows max 5
            self.pytrends.build_payload(keywords_batch, timeframe=timeframe)
            interest_df = self.pytrends.interest_over_time()

            if interest_df.empty:
                return None

            result = {}
            for kw in keywords_batch:
                if kw in interest_df.columns:
                    result[kw] = interest_df[kw].tolist()

            return result

        except Exception as e:
            logger.error(f"Interest over time error: {str(e)}")
            return None
