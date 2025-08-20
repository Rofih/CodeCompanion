import os
import httpx
from typing import List, Optional
from models import SearchResult,CodeContext
import logging

logger = logging.getLogger(__name__)

async def search_brave(query: str, num_results: int = 5) -> List[SearchResult]:
    api_key = os.getenv("BRAVE_API_KEY")
    if not api_key:
        logger.warning("BRAVE_API_KEY not set, returning dummy results")
        return [SearchResult(title="Dummy", url="https://example.com", snippet="Dummy snippet", source="dummy") for _ in range(num_results)]
    
    url = "https://api.search.brave.com/res/v1/web/search"
    headers = {"X-Subscription-Token": api_key}
    params = {"q": query, "count": num_results}
    
    async with httpx.AsyncClient() as client:
        response = await client.get(url, headers=headers, params=params)
    
    if response.status_code != 200:
        logger.error(f"Brave search failed: {response.text}")
        raise Exception("Search failed")
    
    data = response.json()
    results = []
    for item in data.get("web", {}).get("results", []):
        results.append(SearchResult(
            title=item.get("title", ""),
            url=item.get("url", ""),
            snippet=item.get("description", ""),
            source=item.get("profile", {}).get("name", "brave")
        ))
    return results

def generate_search_queries(code_context: CodeContext, user_context: Optional[str]) -> List[str]:
    # Placeholder from original, expand as needed
    queries = [f"{code_context.language} {code_context.purpose} examples"]
    if user_context:
        queries.append(user_context)
    return queries