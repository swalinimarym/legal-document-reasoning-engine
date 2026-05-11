-- ===============================
-- Document Groups
-- ===============================
CREATE TABLE IF NOT EXISTS document_groups (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    group_name TEXT NOT NULL,             -- e.g., "NDA", "MSA"
    document_type TEXT NOT NULL,          -- e.g., "Non-Disclosure Agreement"
    jurisdiction TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ===============================
-- Documents (Versions)
-- ===============================
CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    group_id INTEGER NOT NULL,
    version_label TEXT NOT NULL,          -- e.g., "v1", "v2"
    effective_date DATE,
    file_path TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (group_id) REFERENCES document_groups(id),
    UNIQUE(group_id, version_label)
);

-- ===============================
-- Clauses
-- ===============================
CREATE TABLE IF NOT EXISTS clauses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    document_id INTEGER NOT NULL,
    clause_number TEXT,                   -- e.g., "1.1", "2.3"
    clause_title TEXT,                    -- e.g., "Confidentiality"
    clause_type TEXT,                     -- normalized type
    content TEXT NOT NULL,
    content_hash TEXT,                    -- SHA256 for deterministic diff
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (document_id) REFERENCES documents(id)
);

-- ===============================
-- Clause Embeddings (Future Use)
-- ===============================
CREATE TABLE IF NOT EXISTS clause_embeddings (
    clause_id INTEGER PRIMARY KEY,
    embedding BLOB,                       -- store serialized vector
    model_name TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (clause_id) REFERENCES clauses(id)
);

-- ===============================
-- Indexes (Performance Critical)
-- ===============================
CREATE INDEX IF NOT EXISTS idx_documents_group ON documents(group_id);
CREATE INDEX IF NOT EXISTS idx_clauses_document ON clauses(document_id);
CREATE INDEX IF NOT EXISTS idx_clauses_type ON clauses(clause_type);
CREATE INDEX IF NOT EXISTS idx_clauses_hash ON clauses(content_hash);