import re

QUESTION_INDICATORS = [
    "what", "how", "why", "when", "can", "does", "is", "are",
    "who", "which", "explain", "tell me", "describe"
]

COMPARISON_KEYWORDS = [
    "compare", "difference", "changed", "between", "vs"
]

CLAUSE_KEYWORDS = {
    "confidential": "CONFIDENTIALITY",
    "termination": "TERMINATION",
    "liability": "LIABILITY",
    "indemn": "INDEMNIFICATION",
    "payment": "PAYMENT",
    "governing law": "GOVERNING_LAW",
    "license": "LICENSE"
}

DOCUMENT_GROUPS = [
    "NDA",
    "MSA",
    "SLA",
    "Employment",
    "Software License"
]

def is_natural_language_question(query: str) -> bool:
    query_lower = query.lower().strip()
    return any(query_lower.startswith(indicator) for indicator in QUESTION_INDICATORS)

def detect_comparison_intent(query: str) -> bool:
    query_lower = query.lower()
    return any(keyword in query_lower for keyword in COMPARISON_KEYWORDS)


def detect_versions(query: str):
    pattern = r"\bv\d+\b"
    matches = re.findall(pattern, query.lower())
    return list(set(matches))  # remove duplicates


def detect_group(query: str):
    query_lower = query.lower()
    for group in DOCUMENT_GROUPS:
        if group.lower() in query_lower:
            return group
    return None


def detect_clause_type(query: str):
    query_lower = query.lower()
    for keyword, normalized in CLAUSE_KEYWORDS.items():
        if keyword in query_lower:
            return normalized
    return None


def classify_query(query: str):
    comparison = detect_comparison_intent(query)
    versions = detect_versions(query)
    group = detect_group(query)
    clause_type = detect_clause_type(query)

        # Natural language question → always semantic search
    if is_natural_language_question(query):
        return {
            "intent": "semantic_search",
            "group": group,
            "versions": versions,
            "clause_type": clause_type
        }

    # Decision Logic
    if comparison:
        if len(versions) >= 2:
            return {
                "intent": "comparison",
                "group": group,
                "versions": versions[:2],
                "clause_type": clause_type
            }
        else:
            return {
                "intent": "clarification",
                "group": group,
                "versions": versions,
                "clause_type": clause_type,
                "message": "Please specify two versions for comparison."
            }

    # clause retrieval
    if clause_type and versions:
        return {
            "intent": "clause_retrieval",
            "group": group,
            "versions": versions,
            "clause_type": clause_type
        }

    if clause_type and not versions:
        return {
            "intent": "clarification",
            "group": group,
            "versions": [],
            "clause_type": clause_type,
            "message": "Please specify a document version."
        }
    
    if versions and not clause_type:
        return {
            "intent": "clarification",
            "group": group,
            "versions": versions,
            "clause_type": None,
            "message": "Please specify a clause type (e.g. confidentiality, termination, liability)."
        }

    # Default -> semantic search
    return {
        "intent": "semantic_search",
        "group": group,
        "versions": versions,
        "clause_type": clause_type
    }