import re
import ast
from typing import Dict, Any, List, Optional
from models import CodeContext

def detect_programming_language(code: str, provided_lang: Optional[str] = None) -> str:
    if provided_lang:
        return provided_lang.lower()
    
    patterns = {
        'python': [r'def\s+\w+\(', r'import\s+\w+', r'from\s+\w+\s+import', r'print\s*\(', r'__name__\s*==\s*["\']__main__["\']'],
        'javascript': [r'function\s+\w+\(', r'const\s+\w+\s*=', r'let\s+\w+\s*=', r'var\s+\w+\s*=', r'console\.log\(', r'=>'],
        'typescript': [r'interface\s+\w+', r'type\s+\w+\s*=', r':\s*\w+\s*=', r'<\w+>', r'export\s+(interface|type|class)'],
        'java': [r'public\s+class\s+\w+', r'public\s+static\s+void\s+main', r'System\.out\.println', r'@\w+'],
        'go': [r'package\s+\w+', r'func\s+\w+\(', r'import\s*\(', r'fmt\.Print'],
        'rust': [r'fn\s+\w+\(', r'use\s+\w+::', r'let\s+mut\s+', r'println!\('],
        'cpp': [r'#include\s*<', r'std::', r'cout\s*<<', r'int\s+main\('],
        'c': [r'#include\s*<', r'printf\(', r'int\s+main\(', r'malloc\('],
        'php': [r'<\?php', r'\$\w+', r'function\s+\w+\(', r'echo\s+'],
        'ruby': [r'def\s+\w+', r'puts\s+', r'require\s+', r'class\s+\w+'],
        'swift': [r'func\s+\w+\(', r'var\s+\w+:', r'let\s+\w+:', r'import\s+\w+'],
        'kotlin': [r'fun\s+\w+\(', r'val\s+\w+:', r'var\s+\w+:', r'println\('],
    }
    
    scores = {}
    for lang, lang_patterns in patterns.items():
        score = 0
        for pattern in lang_patterns:
            matches = len(re.findall(pattern, code, re.IGNORECASE))
            score += matches
        scores[lang] = score
    
    detected_lang = max(scores.items(), key=lambda x: x[1])
    return detected_lang[0] if detected_lang[1] > 0 else 'unknown'

def analyze_python_code(code: str) -> Dict[str, Any]:
    try:
        tree = ast.parse(code)
        
        imports = []
        functions = []
        classes = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append(alias.name)
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    imports.append(node.module)
            elif isinstance(node, ast.FunctionDef):
                functions.append(node.name)
            elif isinstance(node, ast.ClassDef):
                classes.append(node.name)
        
        return {
            'imports': imports,
            'functions': functions,
            'classes': classes,
            'functions_classes': functions + classes
        }
    except SyntaxError:
        return {'imports': [], 'functions': [], 'classes': [], 'functions_classes': []}

def analyze_javascript_code(code: str) -> Dict[str, Any]:
    imports = re.findall(r'import\s+.*?from\s+[\'"]([^\'"]+)[\'"]', code)
    requires = re.findall(r'require\s*\(\s*[\'"]([^\'"]+)[\'"]\s*\)', code)
    
    functions = re.findall(r'function\s+(\w+)\s*\(', code)
    arrow_functions = re.findall(r'(?:const|let|var)\s+(\w+)\s*=\s*(?:\([^)]*\)|\w+)\s*=>', code)
    classes = re.findall(r'class\s+(\w+)', code)
    
    return {
        'imports': imports + requires,
        'functions': functions + arrow_functions,
        'classes': classes,
        'functions_classes': functions + arrow_functions + classes
    }

# Assume additional analysis functions like detect_libraries, estimate_code_purpose, assess_complexity, extract_key_concepts
# For brevity, placeholder
def detect_libraries(language: str, imports: List[str], code: str) -> List[str]:
    # Placeholder implementation
    return imports  # Expand as per original

def estimate_code_purpose(code: str, language: str, functions_classes: List[str]) -> str:
    # Placeholder
    return "General purpose"

def assess_complexity(code: str, language: str) -> str:
    # Placeholder
    return "intermediate"

def extract_key_concepts(code: str, language: str) -> List[str]:
    # Placeholder
    return []

def analyze_code_context(code: str, language: str) -> CodeContext:
    if language == 'python':
        analysis = analyze_python_code(code)
    elif language in ['javascript', 'typescript']:
        analysis = analyze_javascript_code(code)
    else:
        analysis = {'imports': [], 'functions': [], 'classes': [], 'functions_classes': []}
    
    libraries = detect_libraries(language, analysis['imports'], code)
    purpose = estimate_code_purpose(code, language, analysis['functions_classes'])
    complexity = assess_complexity(code, language)
    concepts = extract_key_concepts(code, language)
    
    return CodeContext(
        language=language,
        detected_libraries=libraries,
        functions_classes=analysis['functions_classes'],
        imports=analysis['imports'],
        key_concepts=concepts,
        purpose=purpose,
        complexity_level=complexity
    )