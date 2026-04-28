# 🏗️ LegalGPT Architecture Documentation

## Overview

LegalGPT is built using a **modular, layered architecture** that separates concerns across:

1. **Presentation Layer** (HTML/CSS/JavaScript templates)
2. **Application Layer** (Flask routes & business logic)
3. **Data Layer** (SQLite + ChromaDB)
4. **LLM/AI Layer** (Ollama + Embeddings)

## System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                         Frontend Layer                              │
│  (HTML/CSS/JS - Jinja2 Templates)                                  │
│  ├── index.html (Landing)                                          │
│  ├── login.html (Auth)                                             │
│  ├── dashboard.html (User Hub)                                     │
│  ├── chat.html (RAG Interface)                                     │
│  ├── generate.html (Doc Gen)                                       │
│  └── admin.html (Admin Panel)                                      │
└──────────────────────┬──────────────────────────────────────────────┘
                       │ HTTP Requests/Responses
                       ↓
┌──────────────────────────────────────────────────────────────────────┐
│                    Flask Application Layer (app.py)                 │
│                                                                      │
│  Routes:                          Utilities:                        │
│  ├── /login (POST/GET)           ├── login_required decorator      │
│  ├── /register (POST)            ├── allowed_file()               │
│  ├── /dashboard (GET)            ├── Email notifications          │
│  ├── /chat (POST)                └── Session management           │
│  ├── /upload (POST)                                               │
│  ├── /generate (POST)                                             │
│  ├── /advocates (GET/POST)                                        │
│  └── /admin (GET)                                                 │
└──────────────┬──────────────────────────────────────────────────────┘
               │
    ┌──────────┴──────────┬───────────────────┐
    ↓                     ↓                   ↓
┌──────────────┐  ┌──────────────────┐  ┌──────────────────┐
│ RAG Engine   │  │ Doc Generator    │  │ Database Models  │
│ (rag_engine) │  │(doc_generator)   │  │(SQLAlchemy ORM)  │
└──────────────┘  └──────────────────┘  └──────────────────┘
    │                     │                   │
    │                     ↓                   ↓
    │            ReportLab PDF Engine    SQLAlchemy
    │                                        │
    ↓                                        ↓
┌──────────────┐                    ┌──────────────┐
│  ChromaDB    │                    │ SQLite DB    │
│(Vector Store)│                    │ (Persistence)│
└──────────────┘                    └──────────────┘
    │
    ↓
┌──────────────────┐
│   Ollama LLM     │
│   (llama3.2)     │
└──────────────────┘
```

## Component Architecture

### 1. Frontend Layer (Templates)

**Location:** `templates/` directory

| Template | Purpose | Key Features |
|----------|---------|--------------|
| `index.html` | Landing page | Feature showcase, navigation |
| `login.html` | Authentication | Login/register forms, session mgmt |
| `dashboard.html` | User hub | Document list, quick access |
| `chat.html` | RAG chat UI | Message history, input form |
| `generate.html` | Doc generation | Form builder, template selection |
| `advocate.html` | Advocate search | Filter, search, contact details |
| `admin.html` | Admin panel | Statistics, user management |

**Technology:**
- Jinja2 templating engine
- Bootstrap/CSS for styling
- JavaScript for form validation & AJAX

### 2. Application Layer (Flask)

**Location:** `app.py` (main application)

#### Database Models

```python
class User(db.Model):
    """User authentication & profile"""
    - id (PK)
    - name, email (unique), password (hashed)
    - role: 'user' or 'admin'
    - created_at (timestamp)

class Document(db.Model):
    """Uploaded legal documents"""
    - id (PK)
    - user_id (FK) → User
    - filename, original_name
    - doc_type: 'pdf'|'docx'|'txt'
    - uploaded_at (timestamp)

class ChatHistory(db.Model):
    """RAG conversation logs"""
    - id (PK)
    - user_id (FK) → User
    - question (user input)
    - answer (LLM output)
    - timestamp

class Advocate(db.Model):
    """Legal professionals directory"""
    - id (PK)
    - name, specialty, location
    - experience (years)
    - email, phone
    - rating (1-5 stars)
```

#### Route Structure

**Authentication Routes:**
- `GET /` → Index page
- `GET/POST /login` → User login
- `POST /register` → New user signup
- `GET /logout` → Session cleanup

**User Routes:**
- `GET /dashboard` → User dashboard
- `POST /upload` → Document upload
- `POST /chat` → RAG query
- `GET /chat-history` → Conversation history
- `POST /generate` → Document generation
- `GET /download/<doc_id>` → Download PDF

**Advocate Routes:**
- `GET /advocates` → Search advocates
- `GET /advocates/<id>` → Advocate details

**Admin Routes:**
- `GET /admin` → Admin dashboard
- `POST /admin/users` → User management

### 3. RAG Engine (`rag_engine.py`)

**Purpose:** Retrieval-Augmented Generation pipeline

#### Architecture

```python
RAGEngine:
├── __init__()
│   ├── embeddings = OllamaEmbeddings(model="llama3.2")
│   ├── llm = Ollama(model="llama3.2", temperature=0.1)
│   └── splitter = RecursiveCharacterTextSplitter(chunk_size=1000)
│
├── index_document(filepath, user_id)
│   ├── Detect file type (PDF/DOCX/TXT)
│   ├── Load document
│   ├── Split into chunks (1000 tokens, 200 overlap)
│   ├── Generate embeddings
│   ├── Store in ChromaDB (collection: "user_{user_id}")
│   └── Persist to disk
│
└── query(question, user_id)
    ├── Retrieve vectorstore (user_id collection)
    ├── Search for top-4 similar chunks
    ├── Create prompt with context + question
    ├── Call LLM with legal prompt template
    └── Return answer or fallback to direct LLM
```

#### Data Flow: Document Indexing

```
User Upload (PDF/DOCX)
    ↓
[Type Detection] → Appropriate Loader
    ↓
[Document Loaded] → PyPDFLoader | Docx2txtLoader | TextLoader
    ↓
[Raw Text] → RecursiveCharacterTextSplitter
    ↓
[Chunks] → Ollama Embeddings (convert text → vectors)
    ↓
[Vectors] → ChromaDB (persist with user_id collection)
    ↓
[Indexed] → Ready for queries
```

#### Data Flow: Query Processing

```
User Query: "What are NDA terms?"
    ↓
[Embedding] → Convert query to vector
    ↓
[ChromaDB Search] → Find top-4 similar chunks
    ↓
[Context Assembly] → Build prompt with chunks
    ↓
[Prompt]:
    "You are LegalGPT...
     Context: [retrieved chunks]
     Question: What are NDA terms?
     Answer:"
    ↓
[Ollama LLM] → Generate contextual response
    ↓
[Response] → Return to user
```

### 4. Document Generator (`doc_generator.py`)

**Purpose:** Generate production-quality legal PDFs

#### Supported Documents

1. **NDA (Non-Disclosure Agreement)**
   - Parties: Discloser, Recipient
   - Duration, Purpose
   - Confidentiality obligations
   - Exclusions & remedies

2. **Service Contract**
   - Client, Service Provider
   - Scope of services
   - Payment terms
   - Termination clauses

3. **Rent Agreement**
   - Landlord, Tenant
   - Property details
   - Rent amount, payment terms
   - Maintenance responsibilities

4. **Legal Letter**
   - Sender/Recipient
   - Date, Subject
   - Body content
   - Professional formatting

#### PDF Generation Flow

```python
generate_pdf_document(doc_type, details, output_folder):
├── Create SimpleDocTemplate (A4 size, margins)
├── Define styles (title, heading, body)
├── Route to specific builder:
│   ├── _build_nda()
│   ├── _build_contract()
│   ├── _build_rent_agreement()
│   └── _build_legal_letter()
├── Construct story (list of Paragraphs, Tables, Spacers)
├── Build PDF
└── Return filepath
```

### 5. Data Persistence Layer

#### SQLite Database

**Location:** `legalgpt.db`

**Tables:**
- `user` (User authentication)
- `document` (Uploaded documents)
- `chat_history` (Conversation logs)
- `advocate` (Legal professionals)

**Initialization:**
```python
db.create_all()  # Executed on first app.py run
```

#### ChromaDB Vector Store

**Location:** `chroma_db/` directory

**Structure:**
- Collection per user: `user_1`, `user_2`, etc.
- Each collection contains:
  - Vectors (embeddings)
  - Metadata (filename, chunk index)
  - Document chunks (text)

**Persistence:**
- Automatically saved to disk
- Survives app restarts

## Data Models & Relationships

```
User (1) ──────→ (Many) Document
  │
  ├─→ ChatHistory
  └─→ (Can search) Advocate

Document
  ├─ Stored in SQLite
  ├─ File stored in uploads/
  └─ Indexed in ChromaDB (vector store)

ChatHistory
  ├─ Links to User
  ├─ Q&A pairs
  └─ Timestamps for analytics

Advocate
  ├─ Searchable directory
  ├─ Specialty-based filtering
  └─ Rating system
```

## Security Architecture

### Authentication

```python
# Password Security
├── Input: Plain password
├── hash() → werkzeug.generate_password_hash()
├── Store: Hashed password in database
├── Verify: check_password_hash(stored_hash, input_password)
└── Session: Flask session management (user_id, user_role)

# Authorization
├── @login_required decorator checks session
├── Role-based access:
│   ├── 'user' → Own documents only
│   └── 'admin' → All dashboards
└── Route guards on sensitive endpoints
```

### Data Protection

- **Database**: SQLite stored locally (not exposed)
- **Uploads**: Files stored in `uploads/` directory (not web-accessible)
- **Session**: Flask session with secret key
- **API**: No external API keys (local Ollama only)

## Scalability Considerations

### Current Limitations

1. **Single SQLite DB** → Suitable for <1000 users
2. **Single Ollama Instance** → Limited concurrent queries
3. **Local Storage** → No distributed file system

### Future Enhancements

1. **PostgreSQL** instead of SQLite for production
2. **Redis** for session caching & job queues
3. **S3/Cloud Storage** for document persistence
4. **Load Balancing** with multiple Ollama instances
5. **Async Tasks** (Celery) for long-running operations
6. **Database Replication** for redundancy

## Deployment Architecture

### Development (Current)

```
localhost:5000
    ↓
Flask Development Server (single-threaded)
    ↓
SQLite (legalgpt.db)
ChromaDB (chroma_db/)
Ollama (localhost:11434)
```

### Production (Recommended)

```
Domain: legalgpt.example.com
    ↓
Nginx/Apache (Reverse Proxy)
    ↓
Gunicorn (Multi-worker Flask)
    ↓
PostgreSQL (Replicated DB)
Redis (Cache/Sessions)
    ↓
Ollama (Docker container)
    ↓
CloudStorage (S3/GCS)
```

See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for production setup.

## Performance Metrics

| Operation | Time | Notes |
|-----------|------|-------|
| Document Upload & Index | 5-30s | Depends on doc size |
| RAG Query | 3-10s | Ollama LLM inference |
| PDF Generation | 2-5s | ReportLab rendering |
| User Login | <1s | SQLite query |
| Advocate Search | <500ms | In-memory filtering |

## Error Handling

### Graceful Degradation

```python
RAG Query Error:
├── ChromaDB unavailable? → Fall back to direct LLM
├── LLM unavailable? → Return error message with suggestion
└── All down? → HTTP 503 (Service Unavailable)

Document Upload Error:
├── Invalid format? → Reject with error message
├── Storage full? → Suggest cleanup
└── Corrupted file? → Detailed error log
```

### Logging

- Application logs: `print()` to console
- Error tracking: Exception messages
- Future: Implement structured logging (see CONCEPTS.md)

## Configuration Management

### Environment Variables

```env
FLASK_ENV=development|production
FLASK_DEBUG=True|False
SQLALCHEMY_DATABASE_URI=sqlite:///legalgpt.db
OLLAMA_MODEL=llama3.2
UPLOAD_MAX_SIZE=16777216
```

### Secrets Management

- Secret key in `app.secret_key` (hardcoded for dev)
- **Production**: Use environment variables or AWS Secrets Manager

## Integration Points

### External Dependencies

1. **Ollama** (Local LLM service)
   - Endpoint: `http://localhost:11434`
   - Model: `llama3.2`
   - Protocol: REST API

2. **ChromaDB** (Python library)
   - Embedded in app
   - Persists to `chroma_db/`

3. **LangChain** (Orchestration)
   - Document loaders
   - Text splitters
   - RAG chains

### No External APIs

- No cloud LLMs (GPT, Claude)
- No external knowledge bases
- Fully self-contained & offline-capable

## Version Control & CI/CD

### Git Structure

```
main (stable)
 ├── develop (active development)
 └── feature/* (feature branches)
```

### Future CI/CD Pipeline

```
Push to GitHub
    ↓
GitHub Actions:
├── Run tests (pytest)
├── Code quality (pylint)
├── Security scan (bandit)
└── Auto-deploy on main
```

## Conclusion

LegalGPT's architecture prioritizes:

1. **Modularity** - Separated concerns (RAG, Docs, Auth)
2. **Privacy** - Local LLM, no cloud dependencies
3. **Scalability** - Extensible design for growth
4. **Maintainability** - Clear code structure & documentation
5. **Reliability** - Graceful error handling & fallbacks

For questions about specific components, refer to inline code comments or [CONCEPTS.md](CONCEPTS.md).
