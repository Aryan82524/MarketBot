"""SerpAPI service for fetching SERP results."""

import logging
from typing import Optional
from serpapi import GoogleSearch
from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class SerpService:
    """Service for interacting with SerpAPI to fetch search results."""

    def __init__(self):
        self.api_key = settings.SERPAPI_KEY

    def search(self, keyword: str, num_results: int = 10) -> list[dict]:
        """
        Fetch top SERP results for a given keyword.

        Args:
            keyword: The search query keyword.
            num_results: Number of results to return (default 10).

        Returns:
            List of dictionaries with title, link, and snippet for each result.
        """
        if not self.api_key:
            logger.warning("SERPAPI_KEY not configured, returning empty results")
            return []

        try:
            params = {
                "q": keyword,
                "api_key": self.api_key,
                "engine": "google",
                "num": num_results,
                "hl": "en",
                "gl": "us",
            }

            search = GoogleSearch(params)
            results = search.get_dict()

            organic_results = results.get("organic_results", [])

            parsed_results = []
            for result in organic_results[:num_results]:
                parsed_results.append({
                    "position": result.get("position"),
                    "title": result.get("title", ""),
                    "link": result.get("link", ""),
                    "snippet": result.get("snippet", ""),
                    "domain": result.get("displayed_link", ""),
                })

            logger.info(f"SerpAPI returned {len(parsed_results)} results for '{keyword}'")
            return parsed_results

        except Exception as e:
            logger.error(f"SerpAPI error for '{keyword}': {str(e)}")
            return []

    def batch_search(self, keywords: list[str], num_results: int = 10) -> dict[str, list[dict]]:
        """
        Fetch SERP results for multiple keywords.

        Args:
            keywords: List of keywords to search.
            num_results: Number of results per keyword.

        Returns:
            Dictionary mapping each keyword to its SERP results.
        """
        results = {}
        for keyword in keywords:
            results[keyword] = self.search(keyword, num_results)
        return results
