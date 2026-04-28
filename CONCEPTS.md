# 🎓 Key Concepts & Implementation Guide

This document explains the core AI/ML concepts implemented in LegalGPT and how they work together to create an intelligent legal assistant.

## Table of Contents

1. [RAG (Retrieval-Augmented Generation)](#rag-retrieval-augmented-generation)
2. [MCP (Model Context Protocol)](#mcp-model-context-protocol)
3. [Agentic Frameworks](#agentic-frameworks)
4. [Multi-Agent Systems](#multi-agent-systems)
5. [Guardrails](#guardrails)
6. [Observability](#observability)

---

## RAG (Retrieval-Augmented Generation)

### What is RAG?

**RAG** combines information retrieval with generative AI to provide accurate, contextual answers backed by specific documents.

### Why RAG for Legal Domain?

Traditional LLMs have limitations in the legal domain:
- **Outdated knowledge**: Training data is frozen at a point in time
- **Hallucinations**: Generate plausible-sounding but false legal information
- **Generic responses**: No access to specific case documents or contracts

**RAG solves these by:**
1. Retrieving relevant legal documents/context from a vector database
2. Feeding that context to the LLM as grounding
3. Generating answers based on actual legal documents

### LegalGPT's RAG Implementation

#### 1. Document Ingestion Pipeline

```
User uploads legal document (PDF/DOCX/TXT)
    ↓
Document Loader (PyPDFLoader, Docx2txtLoader, TextLoader)
    ├─ Extract text from file
    └─ Preserve formatting metadata
    ↓
Text Splitter (RecursiveCharacterTextSplitter)
    ├─ Split into 1000-token chunks
    ├─ 200-token overlap (context preservation)
    └─ Adaptive boundaries (respects paragraphs)
    ↓
Embeddings Generator (OllamaEmbeddings)
    ├─ Convert each chunk to vector (embedding)
    ├─ Uses llama3.2 model
    └─ Dimension: 4096D vector space
    ↓
Vector Database (ChromaDB)
    ├─ Store embeddings with metadata
    ├─ Create collection per user (user_1, user_2, etc.)
    ├─ Enable similarity search
    └─ Persist to disk (chroma_db/)
```

#### 2. Query Processing

```python
class RAGEngine:
    def query(self, question: str, user_id: int) -> str:
        # Step 1: Get user's vectorstore
        vectorstore = self._get_vectorstore(user_id)
        
        # Step 2: Create retriever (search top-4 similar chunks)
        retriever = vectorstore.as_retriever(search_kwargs={"k": 4})
        
        # Step 3: Create RAG chain
        qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",  # Concatenate retrieved docs
            retriever=retriever,
            chain_type_kwargs={"prompt": LEGAL_PROMPT}
        )
        
        # Step 4: Execute chain with legal prompt template
        result = qa_chain.invoke({"query": question})
        
        # Step 5: Return answer
        return result.get("result", "No information found")
```

#### 3. Legal Prompt Template

```python
LEGAL_PROMPT = PromptTemplate(
    input_variables=["context", "question"],
    template="""You are LegalGPT, an expert AI legal assistant. 
    Use the provided legal context to answer the question accurately and professionally.

    Context:
    {context}

    Question: {question}

    Provide a clear, structured legal answer. If drafting a document, 
    use proper legal formatting.
    If the context doesn't contain enough information, use your general 
    legal knowledge but mention it.

    Answer:"""
)
```

**Key features:**
- `{context}`: Retrieved document chunks
- `{question}`: User query
- Temperature=0.1: Deterministic (not creative) for legal accuracy
- Explicit instructions for legal formatting

#### 4. Example RAG Flow

**User Query:** "What are the NDA payment terms in my contract?"

```
1. User Input:
   Question: "What are the NDA payment terms in my contract?"

2. Embedding:
   Query → OllamaEmbeddings → Vector: [0.23, -0.15, 0.89, ...]

3. Similarity Search:
   ChromaDB retrieves top-4 similar chunks:
   ├─ Chunk 1: "...payment shall be made within 30 days..."
   ├─ Chunk 2: "...consideration for services is $50,000..."
   ├─ Chunk 3: "...invoice issued upon completion of work..."
   └─ Chunk 4: "...late payments subject to 1% monthly interest..."

4. Context Assembly:
   Context = Chunk1 + Chunk2 + Chunk3 + Chunk4
   
5. Prompt Creation:
   {context} = [Retrieved chunks]
   {question} = "What are the NDA payment terms in my contract?"

6. LLM Processing:
   Ollama llama3.2 → Generates answer based on context

7. Output:
   "Based on your contract:
    - Payment: $50,000
    - Timeline: Within 30 days of invoice
    - Late payment penalty: 1% monthly interest
    - Invoice issued upon work completion"
```

#### 5. Fallback Mechanism

If ChromaDB is unavailable:

```python
def query(self, question: str, user_id: int) -> str:
    try:
        # Try RAG approach
        vectorstore = self._get_vectorstore(user_id)
        result = qa_chain.invoke({"query": question})
        return result["result"]
    except Exception as e:
        # Fallback: Direct LLM (no document context)
        print(f"[RAG] Error: {e}, falling back to direct LLM")
        return self._direct_llm(question)
```

### RAG Advantages in LegalGPT

| Advantage | Benefit |
|-----------|---------|
| **Accuracy** | Answers grounded in actual documents |
| **Privacy** | No cloud API dependency |
| **Traceability** | Can cite document sources |
| **Currency** | Latest documents used immediately |
| **Customization** | Per-user document collections |

---

## MCP (Model Context Protocol)

### What is MCP?

**MCP** (Model Context Protocol) is a standardized protocol for tools/services to integrate with language models. It enables:
- **Tool Integration**: LLMs can call external tools/APIs
- **Context Passing**: Structured data exchange
- **Standardized Interface**: Common protocol for multiple tools

### MCP in LegalGPT (Future Implementation)

#### Vision: Multi-Tool Legal Assistant

```
User Request: "Generate an NDA and check my contracts for similar clauses"
    ↓
LegalGPT Agent (MCP-enabled)
    ├─ Tool 1: Generate NDA (doc_generator)
    ├─ Tool 2: Search contracts (RAG query)
    ├─ Tool 3: Compare documents (future)
    └─ Tool 4: Email templates (future)
    ↓
Output: NDA + Comparison Report
```

#### Example MCP Integration

```python
# Future implementation
from mcp import MCPServer, Tool

class LegalMCPServer:
    def __init__(self):
        self.server = MCPServer("LegalGPT")
        
    def register_tools(self):
        # Register available tools
        self.server.add_tool(
            name="generate_nda",
            description="Generate NDA document",
            handler=self.generate_nda_tool
        )
        self.server.add_tool(
            name="query_documents",
            description="Search documents with RAG",
            handler=self.query_documents_tool
        )
        
    def generate_nda_tool(self, parties: str, duration: str):
        """MCP Tool: Generate NDA"""
        return generate_pdf_document(
            doc_type="nda",
            details={"party1": parties[0], "party2": parties[1], "duration": duration}
        )
        
    def query_documents_tool(self, question: str, user_id: int):
        """MCP Tool: Query documents"""
        return self.rag.query(question, user_id)
```

#### Benefits for LegalGPT

1. **Composability**: Chain multiple operations
2. **Standardization**: Follow MCP spec for future integrations
3. **Flexibility**: Add new tools without modifying core
4. **Agent-Friendly**: Enables agentic decision-making

---

## Agentic Frameworks

### What are Agents?

**Agents** are AI systems that:
1. **Perceive** the environment (user request)
2. **Reason** about available actions
3. **Act** by selecting and executing tools
4. **Observe** results and iterate

### LegalGPT's Agentic Approach (Future)

#### Current: Static Workflows

```
User Request → Route Handler → Single Tool (RAG or DocGen) → Response
```

#### Future: Agentic System

```
User Request:
"I need a contract based on template and want to know 
if it complies with labor laws"
    ↓
Agent Reasoning:
├─ Step 1: Retrieve labor law documents
├─ Step 2: Generate contract from template
├─ Step 3: Compare contract with laws
└─ Step 4: Flag compliance issues
    ↓
Tool Calls:
├─ RAG.query("labor law compliance requirements")
├─ DocGen.generate("service_contract")
├─ Analyzer.compare(contract, laws)
└─ Report.generate(issues)
    ↓
Output: Contract + Compliance Report
```

#### Implementation Framework (Conceptual)

```python
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain.tools import Tool

# Define available tools
tools = [
    Tool(
        name="generate_document",
        func=document_generator.generate,
        description="Generate legal documents (NDA, Contract, etc.)"
    ),
    Tool(
        name="query_documents",
        func=rag_engine.query,
        description="Search and retrieve from uploaded documents"
    ),
    Tool(
        name="find_advocates",
        func=advocate_search.search,
        description="Find legal professionals by specialty"
    ),
]

# Create agent with tools
agent = create_openai_tools_agent(
    llm=llm,
    tools=tools,
    prompt=legal_agent_prompt
)

# Execute agent
executor = AgentExecutor(agent=agent, tools=tools, verbose=True)
result = executor.invoke({"input": user_request})
```

#### Key Components

| Component | Purpose |
|-----------|---------|
| **Agent** | Reasoning engine (decides what to do) |
| **Tools** | Available actions (RAG, DocGen, Search, etc.) |
| **Memory** | Conversation context & history |
| **Executor** | Orchestrates agent-tool interaction |

---

## Multi-Agent Systems

### What are Multi-Agent Systems?

**Multi-Agent Systems** involve multiple specialized agents working together:
- Each agent handles specific domain
- Agents communicate & coordinate
- Emergent behavior from agent interaction

### LegalGPT's Multi-Agent Vision

#### Specialized Agent Roles

```
┌──────────────────────────────────────────────────────────┐
│                  Coordinator Agent                       │
│  (Routes requests to appropriate specialists)            │
└────┬─────────────┬──────────────┬──────────────┬─────────┘
     │             │              │              │
     ↓             ↓              ↓              ↓
┌─────────┐  ┌────────┐  ┌──────────┐  ┌──────────┐
│ RAG     │  │ DocGen │  │ Advocate │  │ Analyzer │
│ Agent   │  │ Agent  │  │ Agent    │  │ Agent    │
└─────────┘  └────────┘  └──────────┘  └──────────┘

RAG Agent:
├─ Expertise: Document retrieval & Q&A
├─ Tools: ChromaDB, Ollama
└─ Examples: "What does clause X mean?"

DocGen Agent:
├─ Expertise: Document generation
├─ Tools: ReportLab, document templates
└─ Examples: "Generate an NDA"

Advocate Agent:
├─ Expertise: Legal professional matching
├─ Tools: Advocate database, filters
└─ Examples: "Find a contract lawyer near me"

Analyzer Agent:
├─ Expertise: Document comparison, compliance
├─ Tools: NLP, pattern matching
└─ Examples: "Is this contract compliant?"
```

#### Example Multi-Agent Flow

**User Request:** "Generate an NDA with my startup details and compare it to my reference contract"

```
1. Coordinator Agent parses request:
   ├─ Task 1: Generate NDA (DocGen Agent)
   ├─ Task 2: Retrieve reference contract (RAG Agent)
   └─ Task 3: Compare documents (Analyzer Agent)

2. DocGen Agent:
   - Input: Startup details
   - Output: Generated NDA document

3. RAG Agent:
   - Query: "Retrieve reference contract for comparison"
   - Output: Reference NDA clauses

4. Analyzer Agent:
   - Input: Generated NDA + Reference NDA
   - Output: Clause-by-clause comparison, differences, suggestions

5. Coordinator compiles results:
   - Generated NDA
   - Side-by-side comparison
   - Recommendations for changes
```

#### Benefits

- **Scalability**: Add specialized agents without modifying existing ones
- **Maintainability**: Each agent has clear, focused responsibility
- **Extensibility**: Easy to integrate new expertise areas
- **Reasoning**: Agents can ask other agents for help

---

## Guardrails

### What are Guardrails?

**Guardrails** are safety mechanisms that:
- Validate inputs (prevent prompt injection)
- Constrain outputs (ensure legal compliance)
- Enforce business rules (data privacy, access control)
- Detect & prevent harmful behavior

### LegalGPT's Current Guardrails

#### 1. Input Validation

```python
# File type validation
ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Usage
if not allowed_file(uploaded_file.filename):
    return error("Invalid file type. Only PDF, DOCX, TXT allowed")
```

#### 2. File Size Limits

```python
# Prevent resource exhaustion
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB

# Prevents DoS attacks
```

#### 3. Authentication Guards

```python
# Decorator to protect routes
@login_required
def dashboard():
    # Only authenticated users access
    return render_template('dashboard.html')

# Role-based access
@app.route('/admin')
def admin():
    if session.get('user_role') != 'admin':
        return error("Admin access required"), 403
```

#### 4. Document Access Control

```python
# Users can only access their own documents
@app.route('/document/<doc_id>')
@login_required
def view_document(doc_id):
    doc = Document.query.get(doc_id)
    if doc.user_id != session['user_id']:
        return error("Access denied"), 403
    return send_file(doc.filepath)
```

### Future Guardrails

#### 1. LLM Output Validation

```python
class LegalGuardrails:
    """Validate LLM outputs for legal domain"""
    
    def validate_legal_advice(self, response: str) -> bool:
        """
        Guardrails checklist:
        - No unauthorized legal practice claims
        - Includes disclaimers
        - No advice on criminal matters
        - No financial advice without disclaimer
        """
        checks = [
            self.has_disclaimer(response),
            not self.claims_legal_representation(response),
            self.covers_appropriate_topic(response),
        ]
        return all(checks)
```

#### 2. Prompt Injection Detection

```python
def detect_prompt_injection(user_input: str) -> bool:
    """Detect attempts to manipulate LLM"""
    injection_patterns = [
        r"ignore previous",
        r"system prompt",
        r"you are now",
        r"pretend you",
    ]
    return any(re.search(p, user_input, re.I) for p in injection_patterns)
```

#### 3. Sensitive Data Masking

```python
def mask_sensitive_data(text: str) -> str:
    """Mask sensitive info before logging/storing"""
    # Credit card numbers
    text = re.sub(r'\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}', 'XXXX-XXXX-XXXX-XXXX', text)
    
    # Social security numbers
    text = re.sub(r'\d{3}-\d{2}-\d{4}', 'XXX-XX-XXXX', text)
    
    # Phone numbers
    text = re.sub(r'\d{3}[-.\s]?\d{3}[-.\s]?\d{4}', 'XXX-XXX-XXXX', text)
    
    return text
```

---

## Observability

### What is Observability?

**Observability** means understanding system behavior through:
1. **Logging**: Recording events & errors
2. **Metrics**: Quantifying performance (latency, throughput)
3. **Tracing**: Following request flow through system
4. **Alerting**: Notifying on anomalies

### Why Observability Matters for LegalGPT

- **Debugging**: Understand what went wrong and why
- **Performance**: Identify bottlenecks (RAG queries slow?)
- **Compliance**: Audit trail for legal domain
- **Reliability**: Detect & alert on failures

### LegalGPT's Current Observability

#### 1. Basic Logging

```python
# Error logging
except Exception as e:
    print(f"[RAG] Query error: {e}")
    return self._direct_llm(question)

# Informational logging
print(f"[RAG] Indexing error: {e}")
```

### Future Observability Implementation

#### 1. Structured Logging

```python
import logging
import json

# Configure structured logger
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger('legalgpt')

# Structured log entry
def log_event(event_type: str, user_id: int, details: dict):
    logger.info(json.dumps({
        "timestamp": datetime.utcnow().isoformat(),
        "event_type": event_type,
        "user_id": user_id,
        "details": details
    }))

# Usage
log_event("document_uploaded", user_id=1, details={
    "filename": "contract.pdf",
    "size_mb": 2.5,
    "chunks_created": 45
})
```

#### 2. Metrics Collection

```python
from prometheus_client import Counter, Histogram, Gauge

# Define metrics
rag_queries = Counter('rag_queries_total', 'Total RAG queries')
rag_latency = Histogram('rag_query_seconds', 'RAG query latency')
active_users = Gauge('active_users', 'Currently active users')

# Usage
@rag_queries.count_exceptions()
@rag_latency.time()
def query(question: str, user_id: int) -> str:
    # Query implementation
    pass
```

#### 3. Request Tracing

```python
from opentelemetry import trace, metrics
from opentelemetry.exporter.jaeger import JaegerExporter

# Initialize tracer
jaeger_exporter = JaegerExporter(agent_host_name="localhost")
trace.get_tracer_provider().add_span_processor(
    trace.BatchSpanProcessor(jaeger_exporter)
)

tracer = trace.get_tracer(__name__)

# Trace request flow
@app.route('/chat', methods=['POST'])
def chat():
    with tracer.start_as_current_span("chat_endpoint") as span:
        question = request.json.get('question')
        
        with tracer.start_as_current_span("rag_query"):
            answer = rag.query(question, user_id)
        
        span.set_attribute("question_length", len(question))
        span.set_attribute("answer_length", len(answer))
        
        return jsonify({"answer": answer})
```

#### 4. Alert Thresholds

```python
# Alert if RAG query takes >30 seconds
rag_latency.observe(query_time)
if query_time > 30:
    alert("RAG query slow", severity="warning")

# Alert if LLM service down
if not ollama_health_check():
    alert("Ollama service unavailable", severity="critical")

# Alert if ChromaDB index corrupted
if not validate_chroma_integrity():
    alert("Vector store integrity issue", severity="critical")
```

#### 5. Dashboard (Grafana)

```
Key Metrics Dashboard:
├─ RAG Performance
│  ├─ Queries/min
│  ├─ Avg query latency
│  ├─ Top slow queries
│  └─ Error rate
├─ Document Statistics
│  ├─ Total docs indexed
│  ├─ Avg doc size
│  └─ Storage usage
├─ System Health
│  ├─ LLM availability
│  ├─ Database performance
│  └─ CPU/Memory usage
└─ User Analytics
   ├─ Active users
   ├─ Documents uploaded
   └─ Queries per user
```

---

## Integration: How It All Works Together

### Complete User Flow with All Concepts

**Scenario:** "Generate an NDA and check compliance with labor laws"

```
1. User Input (Guardrails check input for injection)
   Request: "Generate NDA and check labor law compliance"

2. Coordinator Agent decides multi-step process:
   Step 1: Query labor laws (RAG Agent)
   Step 2: Generate NDA (DocGen Agent)
   Step 3: Compare and analyze (Analyzer Agent)

3. RAG Agent executes:
   - Retrieves labor law documents from ChromaDB
   - Uses Ollama to generate embedding
   - Top-4 relevant documents returned
   - Observability: Logs query latency

4. DocGen Agent executes:
   - Generates NDA based on template
   - ReportLab creates PDF
   - Guardrails validate output format

5. Analyzer Agent:
   - Compares NDA with labor law requirements
   - Flags missing clauses
   - Returns compliance report

6. Observability:
   - Logs complete flow execution
   - Tracks metrics (latency, success, errors)
   - Records audit trail for compliance

7. Response returned to user with:
   - Generated NDA
   - Compliance report
   - Recommendations
```

---

## Summary

| Concept | Current Status | Future Enhancement |
|---------|----------------|-------------------|
| **RAG** | ✅ Fully Implemented | Hybrid retrieval (BM25 + semantic) |
| **MCP** | 🔄 Conceptual | Full MCP server implementation |
| **Agentic Frameworks** | 🔄 Conceptual | LangChain agents for multi-step tasks |
| **Multi-Agent Systems** | 🔄 Conceptual | Specialized agents (RAG, DocGen, Analyzer) |
| **Guardrails** | ✅ Basic (auth, file validation) | LLM output validation, prompt injection detection |
| **Observability** | ⚠️ Basic logging | Full tracing, metrics, dashboards |

**Legend:** ✅ = Implemented | 🔄 = Conceptual (design ready) | ⚠️ = Partial

For implementation details, see [ARCHITECTURE.md](ARCHITECTURE.md) and [README.md](README.md).
