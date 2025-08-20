from pydantic import BaseModel
from typing import Optional, List
# Request/Response models

class CodeAnalysisRequest(BaseModel):
    code: str
    language: Optional[str] = None
    context: Optional[str] = None  # Additional context from user

class CodeContext(BaseModel):
    language: str
    detected_libraries: List[str]
    functions_classes: List[str]
    imports: List[str]
    key_concepts: List[str]
    purpose: str
    complexity_level: str

class SearchResult(BaseModel):
    title: str
    url: str
    snippet: str
    source: str

class CodeAnalysisResponse(BaseModel):
    code_context: CodeContext
    search_results: List[SearchResult]
    recommendations: List[str]
    documentation_links: List[str]
    related_concepts: List[str]

class UserInfo(BaseModel):
    user_id: str
    email: Optional[str] = None
    name: Optional[str] = None
    github_username: Optional[str] = None
