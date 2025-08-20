from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi import Depends, HTTPException
from descope import DescopeClient
import logging

logger = logging.getLogger(__name__)

descope_client = DescopeClient(project_id="")

security = HTTPBearer()

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    """Validate session and extract user info"""
    try:
        session = descope_client.validate_session(session_token=credentials.credentials)
        logger.info(f"Session validated for user: {session.get('sub', 'unknown')}")
        return session
    except Exception as e:
        logger.error(f"Session validation failed: {str(e)}")
        raise HTTPException(status_code=401, detail="Invalid or expired session token")

def extract_github_token(session: dict) -> str:
    """Extract GitHub provider token from Descope session"""
    possible_paths = [
        ["token", "provider_token"],
        ["providerTokens", "github"],
        ["oauth", "github", "access_token"],
        ["social_providers", "github", "access_token"],
        ["custom_claims", "provider_tokens", "github"]
    ]
    
    for path in possible_paths:
        current = session
        try:
            for key in path:
                current = current.get(key, {})
            if isinstance(current, str) and current:
                logger.info("Found GitHub token in session")
                return current
        except (AttributeError, TypeError):
            continue
    
    debug_session = {k: type(v).__name__ for k, v in session.items()}
    logger.warning(f"GitHub token not found. Session structure: {debug_session}")
    raise HTTPException(
        status_code=400, 
        detail="GitHub token not found in session. Please reconnect your GitHub account."
    )