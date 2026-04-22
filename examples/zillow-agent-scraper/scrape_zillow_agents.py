"""
Scrape Zillow real estate agent reviews for Maricopa, AZ using the Firecrawl API.

Usage:
  export FIRECRAWL_API_KEY=fc-YOUR_API_KEY
  python scrape_zillow_agents.py

Optionally set FIRECRAWL_API_URL to point at a self-hosted instance.
"""

import os
import json
import requests

FIRECRAWL_API_KEY = os.environ.get("FIRECRAWL_API_KEY", "")
FIRECRAWL_API_URL = os.environ.get("FIRECRAWL_API_URL", "https://api.firecrawl.dev")

TARGET_URL = "https://www.zillow.com/professionals/real-estate-agent-reviews/maricopa-az/?isTopAgent=true"

AGENT_SCHEMA = {
    "type": "object",
    "properties": {
        "agents": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "company": {"type": "string"},
                    "phone": {"type": "string"},
                    "rating": {"type": "number"},
                    "review_count": {"type": "integer"},
                    "recent_sales": {"type": "integer"},
                    "years_experience": {"type": "string"},
                    "specialties": {"type": "string"},
                    "profile_url": {"type": "string"},
                },
            },
        }
    },
}


def scrape_page():
    """Scrape the Zillow page and return markdown + metadata."""
    print(f"Scraping {TARGET_URL} ...")
    resp = requests.post(
        f"{FIRECRAWL_API_URL}/v1/scrape",
        headers={
            "Authorization": f"Bearer {FIRECRAWL_API_KEY}",
            "Content-Type": "application/json",
        },
        json={
            "url": TARGET_URL,
            "formats": ["markdown", "links", "html"],
            "waitFor": 3000,
            "timeout": 60000,
        },
    )
    resp.raise_for_status()
    data = resp.json()
    if not data.get("success"):
        raise RuntimeError(f"Scrape failed: {data}")
    return data["data"]


def extract_agents():
    """Use the /extract endpoint to pull structured agent data via LLM."""
    print(f"Extracting structured agent data from {TARGET_URL} ...")
    resp = requests.post(
        f"{FIRECRAWL_API_URL}/v1/extract",
        headers={
            "Authorization": f"Bearer {FIRECRAWL_API_KEY}",
            "Content-Type": "application/json",
        },
        json={
            "urls": [TARGET_URL],
            "prompt": (
                "Extract all real estate agents listed on this page. "
                "For each agent, get their name, company/brokerage, phone number, "
                "star rating, number of reviews, recent sales count, "
                "years of experience, specialties, and profile URL."
            ),
            "schema": AGENT_SCHEMA,
        },
    )
    resp.raise_for_status()
    data = resp.json()
    if not data.get("success"):
        raise RuntimeError(f"Extract failed: {data}")
    return data["data"]


def main():
    if not FIRECRAWL_API_KEY:
        print("ERROR: Set FIRECRAWL_API_KEY environment variable first.")
        print("  export FIRECRAWL_API_KEY=fc-YOUR_API_KEY")
        return

    print("=" * 60)
    print("  Zillow Top Agent Scraper — Maricopa, AZ")
    print("=" * 60)

    # --- Step 1: Raw scrape ---
    scraped = scrape_page()

    md_path = "zillow_agents_raw.md"
    with open(md_path, "w") as f:
        f.write(scraped.get("markdown", ""))
    print(f"\nRaw markdown saved to {md_path} ({len(scraped.get('markdown', ''))} chars)")

    links = scraped.get("links", [])
    print(f"Found {len(links)} links on the page")

    # --- Step 2: Structured extraction ---
    try:
        extracted = extract_agents()
        json_path = "zillow_agents_extracted.json"
        with open(json_path, "w") as f:
            json.dump(extracted, f, indent=2)
        print(f"\nStructured data saved to {json_path}")

        agents = extracted.get("agents", extracted.get("content", {}).get("agents", []))
        if agents:
            print(f"\nFound {len(agents)} agents:\n")
            for i, agent in enumerate(agents, 1):
                name = agent.get("name", "Unknown")
                company = agent.get("company", "N/A")
                rating = agent.get("rating", "N/A")
                reviews = agent.get("review_count", "N/A")
                phone = agent.get("phone", "N/A")
                print(f"  {i}. {name}")
                print(f"     Company: {company}")
                print(f"     Rating: {rating} ({reviews} reviews)")
                print(f"     Phone: {phone}")
                print()
    except Exception as e:
        print(f"\nStructured extraction failed (requires LLM credits): {e}")
        print("The raw markdown is still available in zillow_agents_raw.md")


if __name__ == "__main__":
    main()
