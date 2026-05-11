import sqlite3
import os
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.abspath(os.path.join(BASE_DIR, "..", "db", "legal_ai.db"))

def get_document_id(conn, group_name, version_label):
    cursor = conn.cursor()
    cursor.execute("""
        SELECT d.id
        FROM documents d
        JOIN document_groups g ON d.group_id = g.id
        WHERE g.group_name = ?
        AND d.version_label = ?
    """, (group_name, version_label))

    row = cursor.fetchone()
    return row[0] if row else None


def get_clauses(conn, document_id, clause_type=None):
    cursor = conn.cursor()

    if clause_type:
        cursor.execute("""
            SELECT clause_type, clause_title, content, content_hash
            FROM clauses
            WHERE document_id = ?
            AND clause_type = ?
        """, (document_id, clause_type))
    else:
        cursor.execute("""
            SELECT clause_type, clause_title, content, content_hash
            FROM clauses
            WHERE document_id = ?
        """, (document_id,))

    rows = cursor.fetchall()

    clauses = {}
    for row in rows:
        key = (row[0], row[1])  # (clause_type, clause_title)
        clauses[key] = {
            "clause_type": row[0],
            "clause_title": row[1],
            "content": row[2],
            "content_hash": row[3]
        }

    return clauses


def compare_documents(group_name, version_a, version_b, clause_type=None):
    if not group_name or not version_a or not version_b:
        return []
    
    conn = sqlite3.connect(DB_PATH)  
    try:
        doc_a_id = get_document_id(conn, group_name, version_a)
        doc_b_id = get_document_id(conn, group_name, version_b)

        if not doc_a_id or not doc_b_id:
            return []

        clauses_a = get_clauses(conn, doc_a_id, clause_type)
        clauses_b = get_clauses(conn, doc_b_id, clause_type)


        all_keys = set(clauses_a.keys()).union(set(clauses_b.keys()))
        results = []

        for key in sorted(all_keys):
            clause_a = clauses_a.get(key)
            clause_b = clauses_b.get(key)

            if clause_a and clause_b:
                status = (
                    "IDENTICAL"
                    if clause_a["content_hash"] == clause_b["content_hash"]
                    else "MODIFIED"
                )

                results.append({
                    "clause_type": key[0],
                    "clause_title": key[1],
                    "status": status,
                    "version_a_text": clause_a["content"],
                    "version_b_text": clause_b["content"]
                })

            elif clause_a:
                results.append({
                    "clause_type": key[0],
                    "clause_title": key[1],
                    "status": "REMOVED",
                    "version_a_text": clause_a["content"],
                    "version_b_text": None
                })

            elif clause_b:
                results.append({
                    "clause_type": key[0],
                    "clause_title": key[1],
                    "status": "ADDED",
                    "version_a_text": None,
                    "version_b_text": clause_b["content"]
                })          

        return results

    finally:
            conn.close()