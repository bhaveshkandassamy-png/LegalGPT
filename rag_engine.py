import os
from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader, TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import OllamaEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_community.llms import Ollama
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate

CHROMA_DIR = "chroma_db"
OLLAMA_MODEL = "llama3.2"

LEGAL_PROMPT = PromptTemplate(
    input_variables=["context", "question"],
    template="""You are LegalGPT, an expert AI legal assistant. Use the provided legal context to answer the question accurately and professionally.

Context:
{context}

Question: {question}

Provide a clear, structured legal answer. If drafting a document, use proper legal formatting.
If the context doesn't contain enough information, use your general legal knowledge but mention it.

Answer:"""
)

class RAGEngine:
    def __init__(self):
        self.embeddings = OllamaEmbeddings(model=OLLAMA_MODEL)
        self.llm = Ollama(model=OLLAMA_MODEL, temperature=0.1)
        self.splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        os.makedirs(CHROMA_DIR, exist_ok=True)

    def _get_vectorstore(self, user_id=None):
        collection = f"user_{user_id}" if user_id else "global"
        return Chroma(
            collection_name=collection,
            embedding_function=self.embeddings,
            persist_directory=CHROMA_DIR
        )

    def index_document(self, filepath: str, user_id: int):
        ext = filepath.rsplit('.', 1)[-1].lower()
        try:
            if ext == 'pdf':
                loader = PyPDFLoader(filepath)
            elif ext == 'docx':
                loader = Docx2txtLoader(filepath)
            else:
                loader = TextLoader(filepath)
            docs = loader.load()
            chunks = self.splitter.split_documents(docs)
            vectorstore = self._get_vectorstore(user_id)
            vectorstore.add_documents(chunks)
            vectorstore.persist()
            return len(chunks)
        except Exception as e:
            print(f"[RAG] Indexing error: {e}")
            return 0

    def query(self, question: str, user_id: int = None) -> str:
        try:
            vectorstore = self._get_vectorstore(user_id)
            retriever = vectorstore.as_retriever(search_kwargs={"k": 4})
            qa_chain = RetrievalQA.from_chain_type(
                llm=self.llm,
                chain_type="stuff",
                retriever=retriever,
                chain_type_kwargs={"prompt": LEGAL_PROMPT},
                return_source_documents=False
            )
            result = qa_chain.invoke({"query": question})
            return result.get("result", "I could not find relevant information. Please upload related documents.")
        except Exception as e:
            # Fallback: Direct LLM without RAG
            print(f"[RAG] Query error: {e}, falling back to direct LLM")
            return self._direct_llm(question)

    def _direct_llm(self, question: str) -> str:
        try:
            prompt = f"""You are LegalGPT, an expert AI legal assistant.
Answer the following legal question professionally and clearly:

{question}

Provide a structured, accurate legal response."""
            return self.llm.invoke(prompt)
        except Exception as e:
            return f"LLM Error: {str(e)}. Please make sure Ollama is running with: ollama serve"
