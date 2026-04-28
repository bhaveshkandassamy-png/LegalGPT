# 🏛️ LegalGPT - AI-Powered Legal Assistant

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Flask](https://img.shields.io/badge/flask-3.0.3-green.svg)](https://flask.palletsprojects.com/)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

An intelligent legal document AI assistant powered by **Retrieval-Augmented Generation (RAG)**, **local LLMs**, and **ChromaDB**. LegalGPT enables users to upload legal documents, ask AI-driven questions, generate legal documents (NDAs, Contracts, Agreements), and connect with legal advocates.

## 🎯 Key Features

- **📄 Document Analysis** - Upload PDF, DOCX, or TXT files and get AI-powered legal insights
- **🤖 RAG-Based Chat** - Ask questions about your documents using ChromaDB + Ollama
- **📋 Document Generation** - Auto-generate NDAs, Service Contracts, Rent Agreements, and Legal Letters
- **👨‍⚖️ Advocate Directory** - Search and connect with legal professionals by specialty
- **🔐 User Authentication** - Secure role-based access (User/Admin)
- **📊 Admin Dashboard** - Monitor users, documents, and chat history
- **💾 Persistent Storage** - SQLite database + ChromaDB vector storage

## 📋 Table of Contents

- [System Requirements](#system-requirements)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running the Application](#running-the-application)
- [Architecture](#architecture)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Key Concepts](#key-concepts)
- [Usage Guide](#usage-guide)
- [Testing](#testing)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)

## 🖥️ System Requirements

| Component | Requirement |
|-----------|-------------|
| **Python** | 3.11 or higher |
| **RAM** | Minimum 8GB (16GB recommended for LLM) |
| **Storage** | 5GB+ (for Ollama LLM model) |
| **OS** | Windows, macOS, Linux |

## 📦 Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/yourusername/LegalGPT.git
cd LegalGPT
```

### Step 2: Install Python Dependencies

```bash
# Create a virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install required packages
pip install -r requirements.txt
```

### Step 3: Install and Run Ollama (Local LLM)

LegalGPT uses **Ollama** to run the LLM locally without cloud dependencies.

```bash
# Download and install from https://ollama.com

# After installation, pull the llama3.2 model (one-time setup)
ollama pull llama3.2

# Keep Ollama running in a separate terminal
ollama serve
```

> **Note:** The llama3.2 model is ~2GB. Initial download takes 5-10 minutes depending on internet speed.

### Step 4: Initialize Database

```bash
python app.py
# Press Ctrl+C after seeing "Running on http://localhost:5000"
# This creates the SQLite database and necessary folders
```

## ⚙️ Configuration

### Environment Variables (Optional)

Create a `.env` file in the project root for custom configuration:

```env
FLASK_ENV=development
FLASK_DEBUG=True
DATABASE_URL=sqlite:///legalgpt.db
OLLAMA_MODEL=llama3.2
UPLOAD_MAX_SIZE=16777216
```

### Database Models

- **User** - Authentication and role management
- **Document** - Uploaded legal documents
- **ChatHistory** - RAG conversation logs
- **Advocate** - Legal professional directory

See [ARCHITECTURE.md](ARCHITECTURE.md) for detailed database schema.

## 🚀 Running the Application

### Start the Flask Server

```bash
# Make sure Ollama is running in another terminal!
python app.py
```

**Output:**
```
 * Running on http://localhost:5000
 * Debug mode: on
```

### Access the Application

Open your browser and navigate to:
```
http://localhost:5000
```

### Default Test Credentials

| Role | Email | Password |
|------|-------|----------|
| **Admin** | `admin@legalgpt.com` | `admin123` |
| **Demo User** | `user@legalgpt.com` | `user123` |

## 🏗️ Architecture

### System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    Flask Web Application                    │
│                  (app.py - Routes & Models)                 │
└─────────────────────────────────────────────────────────────┘
                            ↓
        ┌──────────────────┬──────────────────┐
        ↓                  ↓                  ↓
    ┌─────────┐    ┌──────────────┐   ┌──────────────┐
    │ SQLite  │    │ RAG Engine   │   │ Doc Generator│
    │ Database│    │ (rag_engine) │   │(doc_generat.)│
    └─────────┘    └──────────────┘   └──────────────┘
                        ↓                      ↓
                   ┌─────────────┐        ┌──────────┐
                   │  ChromaDB   │        │ReportLab │
                   │(Vector DB)  │        │(PDF Gen.)│
                   └─────────────┘        └──────────┘
                        ↓
                   ┌─────────────┐
                   │   Ollama    │
                   │   (llama3.2)│
                   └─────────────┘
```

### Data Flow: RAG Pipeline

```
User Document → PDF Loader → Text Splitter → Embeddings (Ollama)
                                                     ↓
                                              ChromaDB Index
                                                     ↓
User Query → Embeddings → Vector Search → Retrieved Context
                                                     ↓
                                   LLM (Ollama) → Answer
```

## 🛠️ Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | HTML5, CSS3, JavaScript | UI/UX |
| **Backend** | Flask 3.0.3 | Web Framework |
| **Database** | SQLite + SQLAlchemy | ORM & Persistence |
| **RAG** | ChromaDB 0.5.3, LangChain | Vector Storage & Orchestration |
| **LLM** | Ollama + llama3.2 | Local Language Model |
| **Embeddings** | OllamaEmbeddings | Text Vectorization |
| **Document Processing** | PyPDF, python-docx, ReportLab | PDF/DOCX Handling |
| **Security** | Werkzeug | Password Hashing |

## 📁 Project Structure

```
LegalGPT/
├── app.py                          # Flask application & routes
├── rag_engine.py                   # RAG pipeline (ChromaDB + Ollama)
├── doc_generator.py                # Legal document generation
├── requirements.txt                # Python dependencies
├── README.md                       # Project documentation (this file)
├── ARCHITECTURE.md                 # Detailed architecture & design
├── CONCEPTS.md                     # MCP, RAG, Guardrails, etc.
├── .gitignore                      # Git ignore rules
│
├── templates/                      # HTML templates
│   ├── index.html                 # Landing page
│   ├── login.html                 # Authentication UI
│   ├── dashboard.html             # User dashboard
│   ├── chat.html                  # RAG chat interface
│   ├── generate.html              # Document generation
│   ├── advocate.html              # Advocate directory
│   └── admin.html                 # Admin panel
│
├── tests/                          # Unit & integration tests
│   ├── __init__.py
│   ├── test_rag_engine.py         # RAG functionality tests
│   ├── test_doc_generator.py      # Document generation tests
│   └── test_auth.py               # Authentication tests
│
├── docs/                           # Documentation
│   ├── API_ENDPOINTS.md           # REST API reference
│   ├── DATABASE_SCHEMA.md         # DB structure
│   └── DEPLOYMENT.md              # Production deployment guide
│
├── uploads/                        # User uploaded documents
├── generated_docs/                 # Generated legal documents
├── chroma_db/                      # ChromaDB vector store
└── legalgpt.db                     # SQLite database
```

## 🎓 Key Concepts

### 1. **Retrieval-Augmented Generation (RAG)**

LegalGPT implements RAG to enhance legal AI accuracy:

- **Document Ingestion**: Users upload legal documents (PDF/DOCX/TXT)
- **Text Chunking**: Documents split into 1000-token chunks with 200-token overlap
- **Embedding**: Chunks converted to embeddings using Ollama
- **Vector Storage**: Embeddings stored in ChromaDB with persistent indexing
- **Retrieval**: User queries matched against stored embeddings (top-4 results)
- **Generation**: Retrieved context + query fed to LLM for answer generation

**Benefit**: More accurate, contextual legal answers than generic LLMs.

See [CONCEPTS.md](CONCEPTS.md) for implementation details.

### 2. **Local LLM with Ollama**

- Runs **llama3.2** model locally (no cloud dependency)
- Privacy-first: All data stays on your machine
- Customizable temperature (0.1 for deterministic legal answers)

### 3. **Multi-User Architecture**

- Separate ChromaDB collections per user (`user_{user_id}`)
- Isolated document access & chat history
- Role-based admin controls

### 4. **Document Generation**

Generates production-ready legal documents:
- **NDA** (Non-Disclosure Agreement)
- **Service Contract**
- **Rent Agreement**
- **Legal Letter**
- Custom formatting with legal standards

## 👥 Usage Guide

### For End Users

#### 1. Register & Login

```
1. Navigate to http://localhost:5000
2. Click "Register" → Fill form → Create account
3. Login with your credentials
```

#### 2. Upload Documents

```
Dashboard → Upload Document
1. Select PDF/DOCX/TXT file
2. Click Upload
3. Document indexed to ChromaDB automatically
```

#### 3. Ask Questions (RAG Chat)

```
Chat → Ask Question
1. Type your legal question
2. LLM retrieves relevant document context
3. Get AI-powered legal answer
```

#### 4. Generate Documents

```
Generate → Select Document Type
1. Choose NDA / Contract / Agreement
2. Fill party details, terms, conditions
3. Download as PDF
```

#### 5. Find Legal Advocates

```
Advocates → Search
1. Filter by specialty or location
2. View advocate details & ratings
3. Contact information displayed
```

### For Administrators

```
Admin Panel (admin@legalgpt.com)
1. View all users & registrations
2. Monitor documents uploaded
3. View chat history analytics
4. Manage advocate directory
5. System statistics & logs
```

## 🧪 Testing

### Run All Tests

```bash
# Ensure virtual environment is activated
pytest tests/ -v
```

### Run Specific Test Suite

```bash
# Test RAG engine
pytest tests/test_rag_engine.py -v

# Test document generation
pytest tests/test_doc_generator.py -v

# Test authentication
pytest tests/test_auth.py -v
```

### Test Coverage

```bash
pytest tests/ --cov=. --cov-report=html
# Coverage report in htmlcov/index.html
```

See [tests/README.md](tests/README.md) for detailed testing documentation.

## 🐛 Troubleshooting

### Issue: "Ollama not running" Error

**Solution:**
```bash
# In a new terminal, start Ollama
ollama serve

# Keep this terminal open while running Flask
```

### Issue: "chromadb version conflict"

**Solution:**
```bash
# Already fixed in requirements.txt (0.5.3 compatible with langchain-chroma 0.1.2)
pip install -r requirements.txt --force-reinstall
```

### Issue: Port 5000 already in use

**Solution:**
```bash
# Find process using port 5000
lsof -i :5000        # macOS/Linux
netstat -ano | findstr :5000  # Windows

# Or use different port
python app.py --port 8000
```

### Issue: Database locked error

**Solution:**
```bash
# Remove old database
rm legalgpt.db

# Restart app (creates new database)
python app.py
```

### Issue: PDF generation fails

**Solution:**
```bash
# Ensure ReportLab is installed
pip install reportlab==4.2.2
```

## 📚 Additional Documentation

- [ARCHITECTURE.md](ARCHITECTURE.md) - System design & database schema
- [CONCEPTS.md](CONCEPTS.md) - MCP, RAG, Guardrails, Observability
- [docs/API_ENDPOINTS.md](docs/API_ENDPOINTS.md) - REST API reference
- [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) - Production deployment
- [CONTRIBUTING.md](CONTRIBUTING.md) - Contribution guidelines

## 🚀 Future Enhancements

- [ ] MCP (Model Context Protocol) integration for multi-agent support
- [ ] Advanced guardrails & safety validation
- [ ] Multi-language legal document support
- [ ] Real-time document collaboration
- [ ] Video consultation scheduling
- [ ] Mobile app (React Native)
- [ ] Advanced observability (Prometheus/Grafana)

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👨‍💻 Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## 📞 Support

For issues, questions, or suggestions:
1. Open an issue on GitHub
2. Check [Troubleshooting](#troubleshooting) section
3. Refer to [ARCHITECTURE.md](ARCHITECTURE.md) for design details

---

**Built with ❤️ for legal professionals and AI enthusiasts**

**Last Updated**: April 2026
