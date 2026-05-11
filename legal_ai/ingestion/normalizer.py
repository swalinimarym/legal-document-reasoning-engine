def normalize_clause_type(title: str) -> str:
    if not title:
        return "OTHER"
    title_lower = title.lower()

    if "confidential" in title_lower:
        return "CONFIDENTIALITY"
    elif "termination" in title_lower:
        return "TERMINATION"
    elif "liability" in title_lower:
        return "LIABILITY"
    elif "indemn" in title_lower:
        return "INDEMNIFICATION"
    elif "payment" in title_lower:
        return "PAYMENT"
    elif "governing law" in title_lower or "jurisdiction" in title_lower:
        return "GOVERNING_LAW"
    elif "license" in title_lower:
        return "LICENSE"
    
    return "OTHER"
    
