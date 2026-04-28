# Database Schema Documentation

## Overview

LegalGPT uses SQLite for development and PostgreSQL for production. This document describes the database schema and relationships.

## Entity Relationship Diagram

```
┌──────────────────────────────────┐
│           USER                   │
├──────────────────────────────────┤
│ id (PK)                          │
│ name                             │
│ email (UNIQUE)                   │
│ password (hashed)                │
│ role (user/admin)                │
│ created_at                       │
└──────────────────────────────────┘
         ▲
         │ (1:N)
         │
    ┌────┴─────────────┬──────────────────┐
    │                  │                  │
    ▼                  ▼                  ▼
┌───────────┐  ┌───────────────┐  ┌──────────────┐
│ DOCUMENT  │  │ CHAT_HISTORY  │  │   ADVOCATE   │
├───────────┤  ├───────────────┤  ├──────────────┤
│ id (PK)   │  │ id (PK)       │  │ id (PK)      │
│ user_id   │  │ user_id       │  │ name         │
│ filename  │  │ question      │  │ specialty    │
│ original..│  │ answer        │  │ location     │
│ doc_type  │  │ timestamp     │  │ experience   │
│ uploaded_at   │               │  │ email        │
└───────────┘  └───────────────┘  │ phone        │
                                   │ rating       │
                                   └──────────────┘
```

## Table Definitions

### USER Table

Stores user account information.

```sql
CREATE TABLE "user" (
    id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100),
    email VARCHAR(120) NOT NULL UNIQUE,
    password VARCHAR(200) NOT NULL,
    role VARCHAR(20) DEFAULT 'user',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Indexes
CREATE INDEX idx_user_email ON "user"(email);
CREATE INDEX idx_user_role ON "user"(role);
```

**Fields:**

| Field | Type | Description | Constraints |
|-------|------|-------------|-------------|
| id | INTEGER | Primary key | AUTOINCREMENT, NOT NULL |
| name | VARCHAR(100) | User full name | Optional |
| email | VARCHAR(120) | Email address | UNIQUE, NOT NULL |
| password | VARCHAR(200) | Hashed password | NOT NULL (hashed with werkzeug) |
| role | VARCHAR(20) | User role | DEFAULT: 'user', Options: 'user', 'admin' |
| created_at | DATETIME | Registration timestamp | DEFAULT: CURRENT_TIMESTAMP |

**Example:**

```sql
INSERT INTO "user" (name, email, password, role)
VALUES (
    'John Doe',
    'john@legalgpt.com',
    '$2b$12$...',  -- hashed password
    'user'
);
```

---

### DOCUMENT Table

Stores uploaded legal documents metadata.

```sql
CREATE TABLE document (
    id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    filename VARCHAR(200),
    original_name VARCHAR(200),
    doc_type VARCHAR(50),
    uploaded_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(user_id) REFERENCES "user" (id)
);

-- Indexes
CREATE INDEX idx_document_user_id ON document(user_id);
CREATE INDEX idx_document_type ON document(doc_type);
```

**Fields:**

| Field | Type | Description | Constraints |
|-------|------|-------------|-------------|
| id | INTEGER | Primary key | AUTOINCREMENT, NOT NULL |
| user_id | INTEGER | Owner user | FOREIGN KEY, NOT NULL |
| filename | VARCHAR(200) | Stored filename | e.g., 'uploads/document_abc123.pdf' |
| original_name | VARCHAR(200) | Original filename | User-provided name |
| doc_type | VARCHAR(50) | Document type | 'pdf', 'docx', 'txt' |
| uploaded_at | DATETIME | Upload timestamp | DEFAULT: CURRENT_TIMESTAMP |

**Example:**

```sql
INSERT INTO document (user_id, filename, original_name, doc_type)
VALUES (
    1,
    'uploads/document_xyz789.pdf',
    'Contract.pdf',
    'pdf'
);
```

**Indexing Strategy:**

- `user_id`: Fast user document retrieval
- `doc_type`: Filter by document type

---

### CHAT_HISTORY Table

Stores RAG conversation logs.

```sql
CREATE TABLE chat_history (
    id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    question TEXT,
    answer TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(user_id) REFERENCES "user" (id)
);

-- Indexes
CREATE INDEX idx_chat_user_id ON chat_history(user_id);
CREATE INDEX idx_chat_timestamp ON chat_history(timestamp);
```

**Fields:**

| Field | Type | Description | Constraints |
|-------|------|-------------|-------------|
| id | INTEGER | Primary key | AUTOINCREMENT, NOT NULL |
| user_id | INTEGER | User who asked | FOREIGN KEY, NOT NULL |
| question | TEXT | User question | Full question text |
| answer | TEXT | LLM answer | Full generated answer |
| timestamp | DATETIME | Query timestamp | DEFAULT: CURRENT_TIMESTAMP |

**Example:**

```sql
INSERT INTO chat_history (user_id, question, answer)
VALUES (
    1,
    'What are the NDA payment terms?',
    'Based on your document, the payment terms are...'
);
```

**Analysis Queries:**

```sql
-- Most active users
SELECT user_id, COUNT(*) as queries
FROM chat_history
GROUP BY user_id
ORDER BY queries DESC
LIMIT 10;

-- Conversation trends
SELECT DATE(timestamp) as date, COUNT(*) as daily_queries
FROM chat_history
GROUP BY DATE(timestamp);
```

---

### ADVOCATE Table

Stores legal professional directory.

```sql
CREATE TABLE advocate (
    id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100),
    specialty VARCHAR(100),
    location VARCHAR(100),
    experience INTEGER,
    email VARCHAR(120),
    phone VARCHAR(20),
    rating FLOAT DEFAULT 4.5
);

-- Indexes
CREATE INDEX idx_advocate_specialty ON advocate(specialty);
CREATE INDEX idx_advocate_location ON advocate(location);
CREATE INDEX idx_advocate_rating ON advocate(rating);
```

**Fields:**

| Field | Type | Description | Constraints |
|-------|------|-------------|-------------|
| id | INTEGER | Primary key | AUTOINCREMENT, NOT NULL |
| name | VARCHAR(100) | Full name | Professional name |
| specialty | VARCHAR(100) | Legal specialization | e.g., 'Contract Law', 'IP Law' |
| location | VARCHAR(100) | Work location | City, State/Country |
| experience | INTEGER | Years of experience | Number of years |
| email | VARCHAR(120) | Contact email | Professional email |
| phone | VARCHAR(20) | Contact phone | Phone number |
| rating | FLOAT | Average rating | DEFAULT: 4.5, Range: 1-5 |

**Example:**

```sql
INSERT INTO advocate (name, specialty, location, experience, email, phone, rating)
VALUES (
    'Jane Smith',
    'Contract Law',
    'New York, NY',
    10,
    'jane@advocates.com',
    '+1-555-0100',
    4.8
);
```

**Search Queries:**

```sql
-- Find advocates by specialty
SELECT * FROM advocate
WHERE specialty = 'Contract Law'
AND rating >= 4.5
ORDER BY experience DESC;

-- Find nearby advocates
SELECT * FROM advocate
WHERE location LIKE '%New York%'
ORDER BY rating DESC;
```

---

## Data Relationships

### User → Document (1:N)

```
One user can have many documents
- Enforced by user_id FK in document table
- CASCADE delete: Delete user → Delete all user's documents
```

```sql
-- Get user's documents
SELECT d.* FROM document d
WHERE d.user_id = 1;

-- Document count per user
SELECT user_id, COUNT(*) as doc_count
FROM document
GROUP BY user_id;
```

### User → ChatHistory (1:N)

```
One user can have many chat sessions
- Enforced by user_id FK in chat_history table
- Used for conversation tracking and analytics
```

```sql
-- Get user's conversation history
SELECT ch.* FROM chat_history ch
WHERE ch.user_id = 1
ORDER BY ch.timestamp DESC;
```

### User → Advocate (N:M)

```
Note: Currently one-directional (No explicit M:M table)
Future: Contact messages could create this relationship
```

---

## Vector Storage (ChromaDB)

In addition to SQL, LegalGPT uses ChromaDB for vector embeddings:

```
ChromaDB Collections:
├── user_1/
│   ├── Vectors (embeddings)
│   ├── Metadata
│   └── Document chunks
├── user_2/
│   ├── Vectors
│   ├── Metadata
│   └── Document chunks
└── global/
    ├── Shared knowledge base
    ├── Public templates
    └── Legal precedents
```

**Storage Location:** `chroma_db/` directory

**Persistence:** Automatically saved to disk

**Collection Naming:** `user_{user_id}` for isolation

---

## Migrations

### SQLAlchemy Create Tables

```python
# In app.py
with app.app_context():
    db.create_all()  # Creates all tables
```

### Adding New Column (Future)

```python
# Step 1: Update model in app.py
class User(db.Model):
    age = db.Column(db.Integer)  # New field

# Step 2: Migrate database
# SQLAlchemy Migrate or manual SQL:
ALTER TABLE "user" ADD COLUMN age INTEGER;
```

---

## Backup Strategy

### SQLite Backup

```bash
# Simple file copy
cp legalgpt.db legalgpt.db.backup

# Automated backup script
sqlite3 legalgpt.db ".backup legalgpt.backup"
```

### PostgreSQL Backup

```bash
# Full database dump
pg_dump legalgpt > legalgpt-backup.sql

# Compressed backup
pg_dump legalgpt | gzip > legalgpt-backup.sql.gz

# Restore
psql legalgpt < legalgpt-backup.sql
```

---

## Performance Optimization

### Key Indexes

| Table | Column | Purpose | Query Performance |
|-------|--------|---------|-------------------|
| user | email | Quick login lookups | 10-100x faster |
| document | user_id | User document queries | 10-50x faster |
| chat_history | user_id, timestamp | Conversation history | 10-30x faster |
| advocate | specialty, location | Advanced search | 5-20x faster |

### Query Optimization Examples

```sql
-- ❌ Slow: No index
SELECT * FROM document WHERE user_id = 1;

-- ✅ Fast: With index
CREATE INDEX idx_document_user_id ON document(user_id);
SELECT * FROM document WHERE user_id = 1;

-- ❌ Slow: Multiple conditions
SELECT * FROM advocate
WHERE specialty LIKE '%Law%'
AND location LIKE '%York%';

-- ✅ Fast: Composite index
CREATE INDEX idx_advocate_specialty_location
ON advocate(specialty, location);
```

---

## Data Privacy & Security

### Sensitive Data Handling

```python
# User passwords are HASHED (never stored plain)
password_hash = generate_password_hash("user_password")
# Hashed: $2b$12$...

# Verification
check_password_hash(password_hash, "user_password")  # True

# Session data
- User ID (safe)
- User role (safe)
- NOT stored: Passwords, tokens
```

### Data Isolation

```sql
-- Users can only see their own documents
-- Enforced in code:
user_documents = Document.query.filter_by(
    user_id=session['user_id']
).all()
```

---

## Growth Projections

| Users | Documents | Chats | Database Size |
|-------|-----------|-------|---------------|
| 100 | 500 | 5K | ~10MB |
| 1000 | 5K | 50K | ~100MB |
| 10K | 50K | 500K | ~1GB |
| 100K | 500K | 5M | ~10GB |

**Recommendations:**

- <1000 users: SQLite is fine
- 1K-10K users: Migrate to PostgreSQL
- 10K+ users: Add replication, sharding

---

## Future Enhancements

- [ ] User preferences table
- [ ] Document sharing/collaboration
- [ ] Version control for documents
- [ ] Conversation rating/feedback
- [ ] User audit logs
- [ ] Document analytics
- [ ] Advocate booking/appointments
- [ ] Payment/subscription tracking

---

Last Updated: April 2026
