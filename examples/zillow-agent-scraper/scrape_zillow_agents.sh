#!/usr/bin/env bash
# Quick curl-based scrape of Zillow top agents in Maricopa, AZ via Firecrawl API.
#
# Usage:
#   export FIRECRAWL_API_KEY=fc-YOUR_API_KEY
#   bash scrape_zillow_agents.sh

set -euo pipefail

API_KEY="${FIRECRAWL_API_KEY:?Set FIRECRAWL_API_KEY first}"
API_URL="${FIRECRAWL_API_URL:-https://api.firecrawl.dev}"
TARGET="https://www.zillow.com/professionals/real-estate-agent-reviews/maricopa-az/?isTopAgent=true"

echo "Scraping $TARGET ..."

curl -s -X POST "${API_URL}/v1/scrape" \
  -H "Authorization: Bearer ${API_KEY}" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "'"${TARGET}"'",
    "formats": ["markdown", "links"],
    "waitFor": 3000,
    "timeout": 60000
  }' | python3 -m json.tool | tee zillow_agents_response.json

echo ""
echo "Full response saved to zillow_agents_response.json"
