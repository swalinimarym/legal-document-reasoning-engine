import re

# More flexible pattern
CLAUSE_PATTERN = r"(?=\n?\d+[\.\)]\s+)"


def split_into_clauses(text: str):
    """
    Splits document into structured clauses.
    """

    raw_clauses = re.split(CLAUSE_PATTERN, text)
    clauses = []

    for block in raw_clauses:
        block = block.strip()
        if not block:
            continue

        # Flexible header match
        header_match = re.match(r"(\d+)[\.\)]\s+(.{0,80})(?:\n|$)", block)

        if not header_match:
            continue

        clause_number = header_match.group(1)
        clause_title = header_match.group(2).strip()

        # Optional: shorten title if too long
        if len(clause_title) > 100:
            clause_title = clause_title[:100]

        # Strip the header line from the content
        content_body = block[header_match.end():].strip()

        clauses.append({
            "clause_number": clause_number,
            "clause_title": clause_title,
            "content": content_body
        })

    return clauses