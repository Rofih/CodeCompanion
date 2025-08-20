from typing import List
from models import CodeContext
from search import SearchResult

def generate_recommendations(code_context: CodeContext, search_results: List[SearchResult]) -> List[str]:
    # Placeholder, enhance with logic
    return [f"Check {result.title} for more info" for result in search_results]

def generate_documentation_links(language: str, libraries: List[str]) -> List[str]:
    docs = []
    lang_docs = {
        'python': [
            'https://docs.python.org/3/',
            'https://peps.python.org/',
            'https://realpython.com/'
        ],
        'javascript': [
            'https://developer.mozilla.org/en-US/docs/Web/JavaScript',
            'https://javascript.info/',
            'https://eloquentjavascript.net/'
        ],
        'typescript': [
            'https://www.typescriptlang.org/docs/',
            'https://typescript-eslint.io/'
        ],
        'java': [
            'https://docs.oracle.com/en/java/',
            'https://docs.oracle.com/javase/tutorial/'
        ],
        'go': [
            'https://golang.org/doc/',
            'https://pkg.go.dev/',
            'https://tour.golang.org/'
        ],
        'rust': [
            'https://doc.rust-lang.org/',
            'https://doc.rust-lang.org/book/',
            'https://docs.rs/'
        ]
    }
    if language in lang_docs:
        docs.extend(lang_docs[language])
    
    library_docs = {
        'react': 'https://react.dev/',
        'vue': 'https://vuejs.org/guide/',
        'django': 'https://docs.djangoproject.com/',
        'flask': 'https://flask.palletsprojects.com/',
        'fastapi': 'https://fastapi.tiangolo.com/',
        'express': 'https://expressjs.com/',
        'numpy': 'https://numpy.org/doc/',
        'pandas': 'https://pandas.pydata.org/docs/',
        'angular': 'https://angular.io/docs'
    }
    for lib in libraries:
        if lib in library_docs:
            docs.append(library_docs[lib])
    
    return docs