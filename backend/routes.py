import httpx
from fastapi import APIRouter, Depends, HTTPException, Query, Body
from typing import List, Any
from datetime import datetime
import json
import asyncio
import logging
from models import (
    CodeAnalysisRequest,
    CodeAnalysisResponse,
    UserInfo,
    SearchResult,
    FeedbackRequest
)
from auth import get_current_user, extract_github_token
from analysis import detect_programming_language, analyze_code_context
from search import search_brave, generate_search_queries
from recommendations import generate_recommendations, generate_documentation_links
from ai import generate_ai_recommendations
from cache import get_from_cache, set_cache

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/me", response_model=UserInfo)
def get_user_info(current_user: dict = Depends(get_current_user)):
    return UserInfo(
        user_id=current_user.get("sub", ""),
        email=current_user.get("email"),
        name=current_user.get("name"),
        github_username=current_user.get("github_username")  # Adjust as per session
    )

@router.post("/analyze-code", response_model=CodeAnalysisResponse)
async def analyze_code(
    request: CodeAnalysisRequest,
    current_user: dict = Depends(get_current_user)
):
    github_token = extract_github_token(current_user)
    
    cache_key = f"analyze:{hash(request.code + (request.language or '') + (request.context or ''))}"
    cached = get_from_cache(cache_key)
    if cached:
        return cached
    
    language = detect_programming_language(request.code, request.language)
    code_context = analyze_code_context(request.code, language)
    
    search_queries = generate_search_queries(code_context, request.context)
    
    all_search_results = []
    for query in search_queries:
        try:
            results = await search_brave(query, num_results=3)
            all_search_results.extend(results)
        except Exception as e:
            logger.warning(f"Search failed for query '{query}': {str(e)}")
    
    seen_urls = set()
    unique_results = []
    for result in all_search_results:
        if result.url not in seen_urls:
            unique_results.append(result)
            seen_urls.add(result.url)
            if len(unique_results) >= 10:
                break
    
    recommendations = generate_recommendations(code_context, unique_results)
    ai_recs = generate_ai_recommendations(code_context, unique_results)
    documentation_links = generate_documentation_links(language, code_context.detected_libraries)
    related_concepts = code_context.key_concepts + [f"{lib} framework" for lib in code_context.detected_libraries]
    
    response = CodeAnalysisResponse(
        code_context=code_context,
        search_results=unique_results,
        recommendations=recommendations,
        ai_recommendations=ai_recs,
        documentation_links=documentation_links,
        related_concepts=list(set(related_concepts))
    )
    
    set_cache(cache_key, response)
    return response

@router.get("/search/web", response_model=List[SearchResult])
async def search_web(
    q: str = Query(..., description="Search query"),
    num_results: int = Query(5, ge=1, le=10),
    current_user: dict = Depends(get_current_user)
):
    return await search_brave(q, num_results)

@router.post("/quick-help")
async def quick_help(
    query: str = Body(..., embed=True),
    current_user: dict = Depends(get_current_user)
) -> Dict[str, Any]:
    search_results = await search_brave(f"programming {query}", num_results=5)
    quick_recommendations = [
        f"Search Stack Overflow for '{query}' related questions",
        "Check official documentation for the specific technology",
        "Look for code examples on GitHub",
        "Consider online tutorials and courses"
    ]
    return {
        "query": query,
        "search_results": search_results,
        "quick_recommendations": quick_recommendations,
        "timestamp": datetime.now().isoformat()
    }

@router.get("/health")
def health_check():
    return {
        "status": "healthy",
        "services": {
            "descope": "operational",
            "cache": f"{len(cache)} items cached",
            "code_analysis": "available",
            "web_search": "available"
        },
        "timestamp": datetime.now().isoformat()
    }

@router.post("/feedback")
async def submit_feedback(
    feedback: FeedbackRequest,
    current_user: dict = Depends(get_current_user)
):
    # Log or save feedback, e.g., to file or DB
    logger.info(f"Feedback received: {feedback.dict()}")
    return {"message": "Feedback submitted successfully"}

@router.get("/repos")
async def get_user_repos(
    current_user: dict = Depends(get_current_user)
):
    github_token = extract_github_token(current_user)
    headers = {
        "Authorization": f"token {github_token}",
        "Accept": "application/vnd.github.v3+json"
    }
    async with httpx.AsyncClient() as client:
        response = await client.get("https://api.github.com/user/repos", headers=headers)
    if response.status_code != 200:
        raise HTTPException(status_code=response.status_code, detail=response.json())
    return response.json()

@router.get("/search/code")
async def search_code_legacy(
    q: str = Query(..., description="The query to search for."),
    current_user: dict = Depends(get_current_user)
):
    github_token = extract_github_token(current_user)
    headers = {
        "Authorization": f"token {github_token}",
        "Accept": "application/vnd.github.v3+json"
    }
    params = {"q": q}
    async with httpx.AsyncClient() as client:
        response = await client.get("https://api.github.com/search/code", headers=headers, params=params)
    if response.status_code != 200:
        raise HTTPException(status_code=response.status_code, detail=response.json())
    return response.json()