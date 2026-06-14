"""Seed the MarketBot database with demo data for dashboard preview."""

import asyncio
import uuid
import json
from datetime import datetime, timezone, timedelta

# Bootstrap the app config before importing models
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app.database import engine, AsyncSessionLocal, Base
from app.models.keyword import Keyword
from app.models.brief import Brief
from app.models.report import Report


DEMO_KEYWORDS = [
    {
        "keyword": "content marketing strategy",
        "topic": "digital marketing",
        "search_intent": "informational",
        "difficulty_score": 6.2,
        "recommended": True,
        "reason": "High search volume with manageable competition. Strong informational intent makes it ideal for long-form content.",
        "search_volume": 14800,
    },
    {
        "keyword": "SEO tools for small business",
        "topic": "digital marketing",
        "search_intent": "transactional",
        "difficulty_score": 4.5,
        "recommended": True,
        "reason": "Lower difficulty with clear buying intent. Great opportunity for product comparison content.",
        "search_volume": 8200,
    },
    {
        "keyword": "social media automation",
        "topic": "digital marketing",
        "search_intent": "informational",
        "difficulty_score": 5.8,
        "recommended": True,
        "reason": "Rising trend with moderate competition. Strong potential for tutorial-style content.",
        "search_volume": 12400,
    },
    {
        "keyword": "email marketing best practices 2026",
        "topic": "digital marketing",
        "search_intent": "informational",
        "difficulty_score": 3.9,
        "recommended": True,
        "reason": "Time-sensitive keyword with low competition. Easy win for fresh, updated content.",
        "search_volume": 6700,
    },
    {
        "keyword": "google ads optimization",
        "topic": "digital marketing",
        "search_intent": "transactional",
        "difficulty_score": 8.1,
        "recommended": False,
        "reason": "Very high competition dominated by major SaaS players. Not recommended unless you have strong domain authority.",
        "search_volume": 22100,
    },
    {
        "keyword": "influencer marketing ROI",
        "topic": "digital marketing",
        "search_intent": "informational",
        "difficulty_score": 4.2,
        "recommended": True,
        "reason": "Growing interest with moderate competition. Data-driven content would perform well here.",
        "search_volume": 5400,
    },
    {
        "keyword": "brand awareness campaigns",
        "topic": "digital marketing",
        "search_intent": "informational",
        "difficulty_score": 5.5,
        "recommended": True,
        "reason": "Steady search volume with opportunities for case study content that competitors lack.",
        "search_volume": 9100,
    },
    {
        "keyword": "marketing analytics dashboard",
        "topic": "digital marketing",
        "search_intent": "navigational",
        "difficulty_score": 7.3,
        "recommended": False,
        "reason": "Dominated by branded results (Google Analytics, HubSpot). Difficult to rank organically.",
        "search_volume": 15600,
    },
    {
        "keyword": "conversion rate optimization tips",
        "topic": "digital marketing",
        "search_intent": "informational",
        "difficulty_score": 5.0,
        "recommended": True,
        "reason": "Actionable keyword with good search volume. Listicle format would rank well.",
        "search_volume": 7800,
    },
    {
        "keyword": "AI marketing automation",
        "topic": "digital marketing",
        "search_intent": "informational",
        "difficulty_score": 3.4,
        "recommended": True,
        "reason": "Rapidly growing keyword with still-low competition. First-mover advantage available.",
        "search_volume": 11200,
    },
]

DEMO_BRIEFS = [
    {
        "title": "The Complete Guide to Content Marketing Strategy in 2026",
        "meta_description": "Learn how to build a winning content marketing strategy. Step-by-step guide with templates, examples, and expert tips for 2026.",
        "target_keyword": "content marketing strategy",
        "secondary_keywords": ["content strategy template", "content marketing plan", "content calendar", "B2B content marketing", "content distribution"],
        "suggested_h1": "Content Marketing Strategy: The Definitive Guide for 2026",
        "content_outline": [
            {"section": "What Is Content Marketing Strategy?", "talking_points": ["Definition and core concepts", "Why every business needs one", "Content marketing vs content strategy"]},
            {"section": "Setting Your Content Marketing Goals", "talking_points": ["SMART goal framework", "Aligning with business objectives", "KPIs to track"]},
            {"section": "Understanding Your Target Audience", "talking_points": ["Building buyer personas", "Customer journey mapping", "Content gap analysis"]},
            {"section": "Content Creation Framework", "talking_points": ["Content types and formats", "Editorial calendar setup", "Quality vs quantity debate"]},
            {"section": "Distribution and Promotion", "talking_points": ["Owned, earned, and paid channels", "Social media amplification", "Email marketing integration"]},
            {"section": "Measuring Success", "talking_points": ["Analytics tools", "ROI calculation", "Iterating based on data"]},
        ],
        "word_count_target": 2200,
        "cta": "Download our free content marketing strategy template",
        "tone": "authoritative yet approachable",
        "search_intent": "informational",
        "status": "approved",
    },
    {
        "title": "10 Best SEO Tools for Small Business (Tested & Ranked)",
        "meta_description": "Discover the top SEO tools for small businesses in 2026. We tested 30+ tools and ranked the best 10 by features, pricing, and ease of use.",
        "target_keyword": "SEO tools for small business",
        "secondary_keywords": ["affordable SEO tools", "best SEO software", "SEO for beginners", "free SEO tools", "keyword research tools"],
        "suggested_h1": "10 Best SEO Tools for Small Business in 2026 (Expert Tested)",
        "content_outline": [
            {"section": "How We Tested These SEO Tools", "talking_points": ["Testing methodology", "Evaluation criteria", "Small business specific needs"]},
            {"section": "Top 10 SEO Tools Comparison Table", "talking_points": ["Feature comparison", "Pricing tiers", "Ease of use ratings"]},
            {"section": "Detailed Tool Reviews", "talking_points": ["Individual tool breakdowns", "Pros and cons", "Best use cases"]},
            {"section": "Free vs Paid SEO Tools", "talking_points": ["When free tools are enough", "ROI of paid tools", "Budget recommendations"]},
            {"section": "How to Choose the Right Tool", "talking_points": ["Decision framework", "Must-have features", "Integration considerations"]},
        ],
        "word_count_target": 3000,
        "cta": "Start your free trial of our top-rated SEO tool",
        "tone": "expert and data-driven",
        "search_intent": "transactional",
        "status": "draft",
    },
    {
        "title": "How AI Is Transforming Marketing Automation in 2026",
        "meta_description": "Explore how AI-powered marketing automation is revolutionizing campaigns. Real examples, tools, and strategies for smarter marketing.",
        "target_keyword": "AI marketing automation",
        "secondary_keywords": ["AI marketing tools", "marketing automation AI", "machine learning marketing", "predictive marketing", "AI content generation"],
        "suggested_h1": "AI Marketing Automation: How Smart Marketers Are Winning in 2026",
        "content_outline": [
            {"section": "The Rise of AI in Marketing", "talking_points": ["Market growth statistics", "Key AI capabilities", "Adoption trends"]},
            {"section": "Top AI Marketing Use Cases", "talking_points": ["Personalization at scale", "Predictive analytics", "Automated content creation"]},
            {"section": "Best AI Marketing Tools", "talking_points": ["Tool recommendations", "Feature comparisons", "Pricing overview"]},
            {"section": "Implementation Guide", "talking_points": ["Getting started steps", "Data requirements", "Team training"]},
            {"section": "Future of AI Marketing", "talking_points": ["Emerging trends", "Ethical considerations", "Preparing your strategy"]},
        ],
        "word_count_target": 1800,
        "cta": "Join our AI marketing automation webinar",
        "tone": "forward-thinking and inspiring",
        "search_intent": "informational",
        "status": "published",
    },
]


async def seed():
    """Insert demo data into the database."""
    print("🌱 Seeding MarketBot database with demo data...\n")

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as db:
        now = datetime.now(timezone.utc)
        keyword_ids = []

        # Insert keywords
        for i, kw_data in enumerate(DEMO_KEYWORDS):
            kw_id = str(uuid.uuid4())
            keyword_ids.append(kw_id)
            keyword = Keyword(
                id=kw_id,
                keyword=kw_data["keyword"],
                topic=kw_data["topic"],
                search_intent=kw_data["search_intent"],
                difficulty_score=kw_data["difficulty_score"],
                recommended=kw_data["recommended"],
                reason=kw_data["reason"],
                search_volume=kw_data["search_volume"],
                trend_data=json.dumps({"value": kw_data["search_volume"], "type": "top"}),
                serp_results=json.dumps([]),
                created_at=now - timedelta(hours=i * 2),
                updated_at=now - timedelta(hours=i * 2),
            )
            db.add(keyword)

        print(f"  ✅ Inserted {len(DEMO_KEYWORDS)} keywords")

        await db.commit()

        # Insert briefs
        for i, brief_data in enumerate(DEMO_BRIEFS):
            brief = Brief(
                id=str(uuid.uuid4()),
                keyword_id=keyword_ids[i],
                title=brief_data["title"],
                meta_description=brief_data["meta_description"],
                target_keyword=brief_data["target_keyword"],
                secondary_keywords=json.dumps(brief_data["secondary_keywords"]),
                suggested_h1=brief_data["suggested_h1"],
                content_outline=json.dumps(brief_data["content_outline"]),
                word_count_target=brief_data["word_count_target"],
                cta=brief_data["cta"],
                internal_linking_suggestions=json.dumps([]),
                tone=brief_data["tone"],
                competitor_angles=json.dumps(["More comprehensive coverage", "Better data and examples", "Actionable templates"]),
                search_intent=brief_data["search_intent"],
                target_audience="digital marketers and business owners",
                status=brief_data["status"],
                full_brief_json=json.dumps(brief_data),
                created_at=now - timedelta(hours=i * 4),
                updated_at=now - timedelta(hours=i * 4),
            )
            db.add(brief)

        print(f"  ✅ Inserted {len(DEMO_BRIEFS)} briefs")

        # Insert a report
        report = Report(
            id=str(uuid.uuid4()),
            title=f"Weekly Campaign Report — {(now - timedelta(days=7)).strftime('%b %d')} to {now.strftime('%b %d, %Y')}",
            period_start=now - timedelta(days=7),
            period_end=now,
            total_briefs=len(DEMO_BRIEFS),
            total_keywords=len(DEMO_KEYWORDS),
            avg_difficulty_score=5.3,
            briefs_by_intent=json.dumps({"informational": 2, "transactional": 1}),
            top_keywords=json.dumps(["AI marketing automation", "email marketing best practices 2026", "influencer marketing ROI"]),
            campaign_summary=(
                "This week was a strong one for MarketBot's SEO campaign. We analyzed 10 keywords across the digital marketing "
                "landscape, identifying 8 recommended targets with an average difficulty score of 5.3/10 — well within our "
                "competitive range. Three comprehensive content briefs were generated, spanning informational and transactional "
                "intents. The standout opportunity is 'AI marketing automation' with a difficulty of just 3.4/10 and rapidly "
                "growing search volume of 11,200 monthly queries. We recommend prioritizing this keyword for immediate content "
                "production. The 'email marketing best practices 2026' keyword also presents a quick win due to its time-sensitive "
                "nature and low competition. Looking ahead, we suggest focusing the next sprint on creating comparison content "
                "for the transactional keywords while building topical authority through the informational pieces."
            ),
            report_json=json.dumps({"status": "complete"}),
            report_html="<h1>Weekly Report</h1>",
            slack_sent=True,
            email_sent=False,
            created_at=now - timedelta(hours=1),
        )
        db.add(report)

        print(f"  ✅ Inserted 1 campaign report")

        await db.commit()

    print("\n🎉 Database seeded successfully!")
    print("   Refresh http://localhost:3000 to see the dashboard populated.\n")


if __name__ == "__main__":
    asyncio.run(seed())
