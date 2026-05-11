import sqlite3
import os
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.abspath(os.path.join(BASE_DIR, "..", "db", "legal_ai.db"))

def version_exists(group, version):
    if not group or not version:
        return False
    conn = sqlite3.connect(DB_PATH)
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT d.id 
            FROM documents d
            JOIN document_groups g ON d.group_id = g.id
            WHERE g.group_name = ? AND d.version_label = ?
        """, (group, version))
        return cursor.fetchone() is not None
    finally:
        conn.close()

def retrieve_clause(group, version, clause_type):
    if not group or not version or not clause_type:
        return []
    
    conn = sqlite3.connect(DB_PATH)
    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT c.clause_title, c.content
            FROM clauses c
            JOIN documents d ON c.document_id = d.id
            JOIN document_groups g ON d.group_id = g.id
            WHERE g.group_name = ?
            AND d.version_label = ?
            AND c.clause_type = ?
        """, (group, version, clause_type))

        rows = cursor.fetchall()
    finally:
        conn.close()

    return [
        {
            "clause_title": row[0],
            "content": row[1]
        }
        for row in rows
    ]

 