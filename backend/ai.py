import os
from openai import OpenAI
from typing import List
from models import CodeContext
from search import SearchResult

def generate_ai_recommendations(code_context: CodeContext, search_results: List[SearchResult]) -> List[str]:
    api_key = os.getenv("XAI_API_KEY")
    if not api_key:
        return ["AI recommendations unavailable - set XAI_API_KEY"]
    
    client = OpenAI(api_key=api_key, base_url="https://api.x.ai/v1")
    
    prompt = f"Generate detailed recommendations for this code context: {code_context.dict()}\nBased on these search results: { [r.dict() for r in search_results] }"
    
    try:
        response = client.chat.completions.create(
            model="grok-3",
            messages=[
                {"role": "system", "content": "You are a helpful code assistant. Provide 3-5 specific recommendations."},
                {"role": "user", "content": prompt}
            ]
        )
        recs = response.choices[0].message.content.strip().split("\n")
        return [rec.strip() for rec in recs if rec.strip()]
    except Exception as e:
        return [f"AI error: {str(e)}"]