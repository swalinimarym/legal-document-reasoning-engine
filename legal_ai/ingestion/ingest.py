import os
import sqlite3
from clause_splitter import split_into_clauses
from normalizer import normalize_clause_type
from pypdf import PdfReader
import hashlib
from embeddings import generate_embedding
import pickle
import logging

logging.basicConfig(level=logging.INFO)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.abspath(os.path.join(BASE_DIR, "..", "db", "legal_ai.db"))
DATA_PATH = os.path.abspath(os.path.join(BASE_DIR, "..", "data"))


# DB_PATH = os.path.join(BASE_DIR, "db/legal_ai.db")
# DB_PATH = os.path.join(BASE_DIR, "legal_ai.db") 
# DATA_PATH = os.path.join(BASE_DIR, "data")


def compute_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def get_or_create_group(conn, group_name):
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id FROM document_groups WHERE group_name=?",
        (group_name,)
    )
    row = cursor.fetchone()

    if row:
        return row[0]

    cursor.execute(
        "INSERT INTO document_groups (group_name, document_type) VALUES (?, ?)",
        (group_name, group_name)
    )
    conn.commit()

    return cursor.lastrowid


def insert_document(conn, group_id, version_label, file_path):
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id FROM documents WHERE group_id=? AND version_label=?",
        (group_id, version_label)
    )
    row = cursor.fetchone()
    if row:
        logging.info(f"Document already exists: group={group_id}, version={version_label}, skipping")
        return row[0]
    cursor.execute(
        """
        INSERT INTO documents (group_id, version_label, file_path)
        VALUES (?, ?, ?)
        """,
        (group_id, version_label, file_path)
    )
    conn.commit()

    return cursor.lastrowid

def insert_clause(conn, document_id, clause):
    cursor = conn.cursor()

    content_hash = compute_hash(clause["content"])
    clause_type = normalize_clause_type(clause["clause_title"])

    cursor.execute(
        """
        INSERT INTO clauses
        (document_id, clause_number, clause_title, clause_type, content, content_hash)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            document_id,
            clause["clause_number"],
            clause["clause_title"],
            clause_type,
            clause["content"],
            content_hash
        )
    )
    conn.commit()
    return cursor.lastrowid

def insert_embedding(conn,clause_id, embedding):
    cursor = conn.cursor()

    cursor.execute(
    """
    INSERT INTO clause_embeddings (clause_id, embedding, model_name)
    VALUES (?, ?, ?)
    """,
    (clause_id, pickle.dumps(embedding), "all-MiniLM-L6-v2")
    )
    conn.commit()

def extract_pdf_text(file_path):
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text

def ingest_folder(group_name):
    conn = sqlite3.connect(DB_PATH)
    try:

        group_id = get_or_create_group(conn, group_name)

        folder_path = os.path.join(DATA_PATH, group_name)
        

        if not os.path.exists(folder_path):
            logging.info(f"Folder not found: {folder_path}")
            return

        for filename in os.listdir(folder_path):
            if not filename.endswith(".pdf"):
                continue

            version_label = filename.replace(".pdf", "").split("_")[-1]
            file_path = os.path.join(folder_path, filename)

            logging.info(f"Ingesting {file_path}...")

            document_id = insert_document(conn, group_id, version_label, file_path)
            text = extract_pdf_text(file_path)

            clauses = split_into_clauses(text)

            for clause in clauses:
                if not clause or not clause.get("content"):
                    continue

                clause_id = insert_clause(conn, document_id, clause)

                embedding = generate_embedding(clause["content"])  
                if embedding is not None:
                    insert_embedding(conn, clause_id, embedding)

            conn.commit()  # Commit once per document

    finally:
        conn.close()
    logging.info("Ingestion complete.")

if __name__ == "__main__":
    ingest_folder("NDA")