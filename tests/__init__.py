# Test Configuration and Helpers

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from app import app, db, User, Document, ChatHistory, Advocate
from rag_engine import RAGEngine
from doc_generator import generate_pdf_document

@pytest.fixture
def client():
    """Create test Flask client"""
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.session.remove()
        db.drop_all()

@pytest.fixture
def init_db(client):
    """Initialize database with test data"""
    with app.app_context():
        # Create test user
        user = User(
            name='Test User',
            email='test@legalgpt.com',
            password='hashed_password123',
            role='user'
        )
        db.session.add(user)
        db.session.commit()
        
        # Create admin
        admin = User(
            name='Admin User',
            email='admin@legalgpt.com',
            password='hashed_admin123',
            role='admin'
        )
        db.session.add(admin)
        db.session.commit()
        
        yield client

@pytest.fixture
def sample_pdf_path(tmp_path):
    """Create a sample PDF file for testing"""
    pdf_path = tmp_path / "sample.pdf"
    # Note: In real tests, use a valid PDF file
    pdf_path.write_text("Sample PDF content")
    return str(pdf_path)
