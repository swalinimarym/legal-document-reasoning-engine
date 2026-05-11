import sqlite3
import os 
import logging

logging.basicConfig(level=logging.INFO)

def create_database():
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(BASE_DIR, "legal_ai.db")
    SCHEMA_PATH = os.path.join(BASE_DIR, "schema.sql")

    conn = sqlite3.connect(db_path)
    try:
        with open(SCHEMA_PATH, "r") as f:
            conn.executescript(f.read())
            logging.info("Database initialized successfully.")
        conn.commit()
    except Exception as e:
        conn.close()
        os.remove(db_path)  # Wipe partial DB so re-run starts clean
        raise RuntimeError(f"Schema initialization failed, db removed: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    create_database()