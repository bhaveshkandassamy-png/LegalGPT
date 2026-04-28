# API Endpoints Reference

## Base URL

```
http://localhost:5000
```

## Authentication Endpoints

### POST /register

Register a new user account.

**Request:**
```json
{
  "name": "John Doe",
  "email": "john@legalgpt.com",
  "password": "securepassword123"
}
```

**Response (Success - 200):**
```json
{
  "success": true,
  "message": "User registered successfully"
}
```

**Response (Error - 400):**
```json
{
  "success": false,
  "message": "Email already exists"
}
```

---

### POST /login

Authenticate user and create session.

**Request:**
```json
{
  "email": "john@legalgpt.com",
  "password": "securepassword123"
}
```

**Response (Success - 200):**
```json
{
  "success": true,
  "role": "user"
}
```

**Response (Error - 401):**
```json
{
  "success": false,
  "message": "Invalid credentials"
}
```

---

### GET /logout

Logout user and clear session.

**Response (200):**
```json
{
  "success": true,
  "message": "Logged out successfully"
}
```

---

## User Endpoints

### GET /dashboard

Get user dashboard data.

**Authentication Required:** Yes  
**Role:** user, admin

**Response (200):**
```json
{
  "user_name": "John Doe",
  "documents_count": 5,
  "recent_chats": 3,
  "storage_used": "25MB"
}
```

---

### POST /upload

Upload a legal document.

**Authentication Required:** Yes  
**Content-Type:** multipart/form-data

**Parameters:**
- `file`: PDF/DOCX/TXT file

**Response (Success - 200):**
```json
{
  "success": true,
  "message": "Document uploaded successfully",
  "document_id": 123,
  "chunks_created": 45,
  "storage_location": "uploads/document_abc123.pdf"
}
```

**Response (Error - 400):**
```json
{
  "success": false,
  "message": "Invalid file type. Only PDF, DOCX, TXT allowed",
  "allowed": ["pdf", "docx", "txt"]
}
```

---

### GET /documents

List user's uploaded documents.

**Authentication Required:** Yes

**Query Parameters:**
- `page`: Page number (default: 1)
- `limit`: Results per page (default: 10)

**Response (200):**
```json
{
  "documents": [
    {
      "id": 1,
      "name": "Contract.pdf",
      "doc_type": "contract",
      "size_kb": 250,
      "uploaded_at": "2026-04-28T10:30:00Z",
      "chunks": 45
    }
  ],
  "total": 15,
  "page": 1,
  "pages": 2
}
```

---

### DELETE /documents/<doc_id>

Delete a document.

**Authentication Required:** Yes

**Response (Success - 200):**
```json
{
  "success": true,
  "message": "Document deleted"
}
```

---

## RAG Chat Endpoints

### POST /chat

Query documents using RAG.

**Authentication Required:** Yes

**Request:**
```json
{
  "question": "What are the NDA terms?",
  "document_id": 123
}
```

**Response (Success - 200):**
```json
{
  "answer": "Based on your document, the NDA includes...",
  "sources": [
    {
      "document": "Contract.pdf",
      "relevance": 0.95,
      "excerpt": "..."
    }
  ],
  "execution_time_ms": 3500
}
```

---

### GET /chat-history

Get user's chat history.

**Authentication Required:** Yes

**Query Parameters:**
- `page`: Page number
- `limit`: Results per page

**Response (200):**
```json
{
  "history": [
    {
      "id": 1,
      "question": "What are NDA terms?",
      "answer": "The NDA terms include...",
      "timestamp": "2026-04-28T10:30:00Z"
    }
  ],
  "total": 42
}
```

---

## Document Generation Endpoints

### POST /generate

Generate a legal document.

**Authentication Required:** Yes

**Request:**
```json
{
  "doc_type": "nda",
  "details": {
    "party1": "Company A",
    "party2": "Company B",
    "duration": "2 years",
    "purpose": "business collaboration"
  }
}
```

**Supported doc_type values:**
- `nda` - Non-Disclosure Agreement
- `contract` - Service Contract
- `rent` - Rent Agreement
- `letter` - Legal Letter

**Response (Success - 200):**
```json
{
  "success": true,
  "document_id": 456,
  "filename": "nda_abc123.pdf",
  "download_url": "/download/456",
  "generated_at": "2026-04-28T10:35:00Z"
}
```

---

### GET /download/<doc_id>

Download a generated document.

**Authentication Required:** Yes

**Response:**
- Binary PDF file
- Headers:
  - `Content-Type: application/pdf`
  - `Content-Disposition: attachment; filename="nda_abc123.pdf"`

---

## Advocate Endpoints

### GET /advocates

Search legal professionals.

**Query Parameters:**
- `specialty`: Legal specialty (optional)
- `location`: Location/city (optional)
- `min_rating`: Minimum rating (default: 0)
- `page`: Page number

**Response (200):**
```json
{
  "advocates": [
    {
      "id": 1,
      "name": "Jane Smith",
      "specialty": "Contract Law",
      "location": "New York",
      "experience": 10,
      "rating": 4.8,
      "email": "jane@advocates.com",
      "phone": "+1-555-0100"
    }
  ],
  "total": 125,
  "page": 1,
  "pages": 13
}
```

---

### GET /advocates/<advocate_id>

Get advocate details.

**Response (200):**
```json
{
  "id": 1,
  "name": "Jane Smith",
  "specialty": "Contract Law",
  "location": "New York, NY",
  "experience": 10,
  "rating": 4.8,
  "reviews_count": 32,
  "email": "jane@advocates.com",
  "phone": "+1-555-0100",
  "bio": "Expert in contract negotiation...",
  "availability": "Available for consultations"
}
```

---

### POST /advocates/contact

Send message to advocate.

**Authentication Required:** Yes

**Request:**
```json
{
  "advocate_id": 1,
  "subject": "NDA Review Request",
  "message": "Can you review my NDA?"
}
```

**Response (200):**
```json
{
  "success": true,
  "message": "Message sent to advocate"
}
```

---

## Admin Endpoints

### GET /admin

Get admin dashboard.

**Authentication Required:** Yes  
**Role:** admin

**Response (200):**
```json
{
  "stats": {
    "total_users": 150,
    "total_documents": 2450,
    "total_chats": 5230,
    "storage_used_gb": 12.5
  },
  "recent_users": [...],
  "system_health": {
    "ollama_status": "running",
    "chromadb_status": "healthy",
    "database_status": "connected"
  }
}
```

---

### GET /admin/users

List all users (admin only).

**Authentication Required:** Yes  
**Role:** admin

**Response (200):**
```json
{
  "users": [
    {
      "id": 1,
      "name": "John Doe",
      "email": "john@legalgpt.com",
      "role": "user",
      "documents": 5,
      "last_active": "2026-04-28T10:00:00Z",
      "created_at": "2026-04-20T08:00:00Z"
    }
  ],
  "total": 150
}
```

---

### DELETE /admin/users/<user_id>

Delete a user (admin only).

**Authentication Required:** Yes  
**Role:** admin

**Response (200):**
```json
{
  "success": true,
  "message": "User deleted"
}
```

---

### GET /admin/documents

List all documents (admin only).

**Authentication Required:** Yes  
**Role:** admin

**Response (200):**
```json
{
  "documents": [
    {
      "id": 1,
      "user_id": 5,
      "filename": "contract.pdf",
      "size_kb": 250,
      "uploaded_at": "2026-04-28T10:00:00Z"
    }
  ],
  "total": 2450
}
```

---

## Error Codes

| Code | Message | Description |
|------|---------|-------------|
| 200 | OK | Request successful |
| 400 | Bad Request | Invalid parameters |
| 401 | Unauthorized | Authentication required |
| 403 | Forbidden | Access denied |
| 404 | Not Found | Resource not found |
| 413 | Payload Too Large | File too large (>16MB) |
| 500 | Internal Server Error | Server error |
| 503 | Service Unavailable | Ollama/ChromaDB down |

---

## Rate Limiting

Currently no rate limiting. Future versions will implement:
- 100 requests/minute per user
- 10 file uploads/hour per user
- 50 documents generation/day per user

---

## Authentication

Use Flask session for authentication. Set cookie automatically after login:

```
Cookie: session=<encrypted_session_token>
```

All authenticated endpoints require valid session cookie.

---

## CORS

CORS not enabled. For frontend integration on different domains, update `app.py`:

```python
from flask_cors import CORS
CORS(app, origins=['https://yourdomain.com'])
```

---

## Webhook Events (Future)

Planned webhook events:
- `document.uploaded`
- `chat.completed`
- `document.generated`
- `advocate.contacted`

---

Last Updated: April 2026
