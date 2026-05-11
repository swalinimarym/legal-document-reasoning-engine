import pickle
import numpy as np
from ingestion.embeddings import generate_embedding
import sqlite3

import os
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.abspath(os.path.join(BASE_DIR, "..", "db", "legal_ai.db"))

def cosine_similarity(a, b):
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)

    if norm_a == 0 or norm_b == 0:
        return 0.0

    return np.dot(a, b) / (norm_a * norm_b)

def semantic_clause_search(query):
    conn = sqlite3.connect(DB_PATH)

    try:
        query_embedding = generate_embedding(query)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT c.clause_title, c.content, clause_embeddings.embedding
            FROM clauses c
            JOIN clause_embeddings
            ON c.id = clause_embeddings.clause_id
        """)

        rows = cursor.fetchall()
        scored = []

        for row in rows:
            title, content, emb_blob = row

            if not emb_blob:
                continue

            try:
                emb = pickle.loads(emb_blob)
            except:
                continue

            score = cosine_similarity(query_embedding, emb)

            scored.append((score, title, content))

        scored.sort(reverse=True)

        return [
            {
                "score": float(round(float(row[0]),4)),
                "clause_title": row[1],
                "content": row[2]
            }
            for row in scored[:3]
        ]
    finally:
        conn.close()