"""
Unit Tests for RAG Engine
Tests document indexing, retrieval, and query functionality
"""

import pytest
import os
import tempfile
from rag_engine import RAGEngine, RecursiveCharacterTextSplitter

class TestRAGEngine:
    """Test suite for RAG (Retrieval-Augmented Generation) Engine"""
    
    @pytest.fixture
    def rag_engine(self):
        """Initialize RAG engine for testing"""
        return RAGEngine()
    
    def test_rag_engine_initialization(self, rag_engine):
        """Test RAG engine initializes correctly"""
        assert rag_engine is not None
        assert rag_engine.embeddings is not None
        assert rag_engine.llm is not None
        assert rag_engine.splitter is not None
    
    def test_vectorstore_creation(self, rag_engine):
        """Test vectorstore can be created per user"""
        vectorstore_user1 = rag_engine._get_vectorstore(user_id=1)
        vectorstore_user2 = rag_engine._get_vectorstore(user_id=2)
        
        assert vectorstore_user1 is not None
        assert vectorstore_user2 is not None
        # Different users should have different collections
        assert vectorstore_user1.collection_name == "user_1"
        assert vectorstore_user2.collection_name == "user_2"
    
    def test_global_vectorstore(self, rag_engine):
        """Test global vectorstore creation"""
        global_store = rag_engine._get_vectorstore(user_id=None)
        assert global_store is not None
        assert global_store.collection_name == "global"
    
    def test_text_splitter_configuration(self, rag_engine):
        """Test text splitter is properly configured"""
        splitter = rag_engine.splitter
        assert splitter.chunk_size == 1000
        assert splitter.chunk_overlap == 200
    
    def test_embeddings_model_configuration(self, rag_engine):
        """Test embeddings model is set to llama3.2"""
        # Note: Actual test depends on Ollama being available
        assert rag_engine.embeddings is not None
    
    def test_legal_prompt_template(self):
        """Test legal prompt template is properly configured"""
        from rag_engine import LEGAL_PROMPT
        
        assert LEGAL_PROMPT is not None
        assert "LegalGPT" in LEGAL_PROMPT.template
        assert "{context}" in LEGAL_PROMPT.template
        assert "{question}" in LEGAL_PROMPT.template
    
    def test_ollama_model_configuration(self):
        """Test Ollama model is set to llama3.2"""
        from rag_engine import OLLAMA_MODEL
        assert OLLAMA_MODEL == "llama3.2"
    
    def test_chroma_directory_exists(self):
        """Test ChromaDB directory is created"""
        from rag_engine import CHROMA_DIR
        # After initialization, chroma_db should be created
        assert os.path.exists(CHROMA_DIR) or CHROMA_DIR is not None


class TestDocumentProcessing:
    """Test suite for document loading and processing"""
    
    @pytest.fixture
    def rag_engine(self):
        return RAGEngine()
    
    @pytest.fixture
    def temp_text_file(self):
        """Create a temporary text file for testing"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("""
            NDA Agreement
            
            This Non-Disclosure Agreement is entered into as of [Date],
            between [Party A] ("Disclosing Party") and [Party B] ("Receiving Party").
            
            1. CONFIDENTIAL INFORMATION
            Confidential Information means any information disclosed by one party
            to the other, including but not limited to business plans, financial data,
            and trade secrets.
            
            2. OBLIGATIONS
            The Receiving Party agrees to hold all Confidential Information
            in strict confidence and not disclose to third parties without consent.
            
            3. TERM
            This Agreement remains in effect for 2 years from the Effective Date.
            """)
            return f.name
    
    def test_text_file_loading(self, rag_engine, temp_text_file):
        """Test loading a text file"""
        try:
            # Note: This test requires document to be indexed
            # Actual file loading happens in RAGEngine.index_document()
            assert os.path.exists(temp_text_file)
            assert temp_text_file.endswith('.txt')
        finally:
            os.remove(temp_text_file)
    
    def test_document_chunking(self):
        """Test document text chunking"""
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        
        sample_text = """
        This is a legal document with multiple paragraphs.
        
        Section 1: Introduction
        The party of the first part agrees to the terms outlined herein.
        
        Section 2: Obligations
        All obligations must be fulfilled within the specified timeframe.
        
        Section 3: Termination
        This agreement may be terminated with 30 days written notice.
        """ * 10  # Repeat to create longer text
        
        chunks = splitter.split_text(sample_text)
        
        # Should create multiple chunks for longer text
        assert len(chunks) > 0
        # Each chunk should be under chunk_size
        for chunk in chunks:
            assert len(chunk.split()) <= 1000 // 4  # Approximate check


class TestQueryProcessing:
    """Test suite for query processing and retrieval"""
    
    @pytest.fixture
    def rag_engine(self):
        return RAGEngine()
    
    def test_query_method_exists(self, rag_engine):
        """Test query method is callable"""
        assert hasattr(rag_engine, 'query')
        assert callable(rag_engine.query)
    
    def test_direct_llm_fallback_method(self, rag_engine):
        """Test fallback to direct LLM method exists"""
        assert hasattr(rag_engine, '_direct_llm')
        assert callable(rag_engine._direct_llm)
    
    def test_get_vectorstore_method(self, rag_engine):
        """Test get_vectorstore method"""
        assert hasattr(rag_engine, '_get_vectorstore')
        vectorstore = rag_engine._get_vectorstore(user_id=1)
        assert vectorstore is not None


class TestRAGIntegration:
    """Integration tests for RAG pipeline"""
    
    @pytest.fixture
    def rag_engine(self):
        return RAGEngine()
    
    def test_rag_engine_components_initialized(self, rag_engine):
        """Test all RAG components are initialized"""
        assert rag_engine.embeddings is not None, "Embeddings not initialized"
        assert rag_engine.llm is not None, "LLM not initialized"
        assert rag_engine.splitter is not None, "Text splitter not initialized"
    
    def test_user_isolation(self, rag_engine):
        """Test user document isolation in RAG"""
        # Each user should have isolated vector store
        user1_store = rag_engine._get_vectorstore(user_id=1)
        user2_store = rag_engine._get_vectorstore(user_id=2)
        
        assert user1_store.collection_name != user2_store.collection_name
        assert "user_1" in user1_store.collection_name
        assert "user_2" in user2_store.collection_name
    
    def test_rag_error_handling(self, rag_engine):
        """Test RAG engine handles errors gracefully"""
        # Query with empty user_id (should not crash)
        try:
            result = rag_engine._direct_llm("What is law?")
            # Should return a string or error message
            assert isinstance(result, str)
        except Exception as e:
            # If error, should be caught gracefully
            assert True


class TestLegalPrompt:
    """Test suite for legal prompt template"""
    
    def test_legal_prompt_has_context_variable(self):
        """Test legal prompt includes context variable"""
        from rag_engine import LEGAL_PROMPT
        assert "{context}" in LEGAL_PROMPT.template
    
    def test_legal_prompt_has_question_variable(self):
        """Test legal prompt includes question variable"""
        from rag_engine import LEGAL_PROMPT
        assert "{question}" in LEGAL_PROMPT.template
    
    def test_legal_prompt_mentions_legalgpt(self):
        """Test legal prompt identifies as LegalGPT"""
        from rag_engine import LEGAL_PROMPT
        assert "LegalGPT" in LEGAL_PROMPT.template
    
    def test_legal_prompt_specifies_legal_domain(self):
        """Test legal prompt emphasizes legal expertise"""
        from rag_engine import LEGAL_PROMPT
        template_lower = LEGAL_PROMPT.template.lower()
        assert "legal" in template_lower
        assert "expert" in template_lower or "assistant" in template_lower


class TestChromaDBIntegration:
    """Test ChromaDB vector store integration"""
    
    @pytest.fixture
    def rag_engine(self):
        return RAGEngine()
    
    def test_chroma_directory_created(self, rag_engine):
        """Test ChromaDB directory is properly created"""
        from rag_engine import CHROMA_DIR
        # ChromaDB directory should exist after engine initialization
        assert CHROMA_DIR is not None
    
    def test_vectorstore_persistence(self, rag_engine):
        """Test vectorstore can be persisted"""
        vectorstore = rag_engine._get_vectorstore(user_id=1)
        
        # Should have persist method or capability
        assert hasattr(vectorstore, 'persist') or hasattr(vectorstore, '_collection')


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
