"""
Unit Tests for Authentication & User Management
Tests login, registration, and session management
"""

import pytest
import json
from werkzeug.security import generate_password_hash, check_password_hash
from app import app, db, User

@pytest.fixture
def client():
    """Create test client with in-memory database"""
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.session.remove()
        db.drop_all()

class TestAuthentication:
    """Test suite for user authentication"""
    
    def test_index_page_loads(self, client):
        """Test index page is accessible"""
        response = client.get('/')
        assert response.status_code == 200
        assert b'LegalGPT' in response.data or b'Login' in response.data
    
    def test_login_page_loads(self, client):
        """Test login page renders"""
        response = client.get('/login')
        assert response.status_code == 200
    
    def test_user_registration_success(self, client):
        """Test successful user registration"""
        response = client.post('/register',
            data=json.dumps({
                'name': 'John Doe',
                'email': 'john@legalgpt.com',
                'password': 'securepass123'
            }),
            content_type='application/json'
        )
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True
        
        # Verify user was created
        with app.app_context():
            user = User.query.filter_by(email='john@legalgpt.com').first()
            assert user is not None
            assert user.name == 'John Doe'
            assert user.role == 'user'
    
    def test_user_registration_duplicate_email(self, client):
        """Test registration fails with duplicate email"""
        # Register first user
        client.post('/register',
            data=json.dumps({
                'name': 'John Doe',
                'email': 'john@legalgpt.com',
                'password': 'securepass123'
            }),
            content_type='application/json'
        )
        
        # Try to register with same email
        response = client.post('/register',
            data=json.dumps({
                'name': 'Jane Doe',
                'email': 'john@legalgpt.com',
                'password': 'differentpass'
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == False
        assert 'already exists' in data['message'].lower()
    
    def test_user_login_success(self, client):
        """Test successful user login"""
        # Create user
        with app.app_context():
            user = User(
                name='John Doe',
                email='john@legalgpt.com',
                password=generate_password_hash('securepass123'),
                role='user'
            )
            db.session.add(user)
            db.session.commit()
        
        # Login
        response = client.post('/login',
            data=json.dumps({
                'email': 'john@legalgpt.com',
                'password': 'securepass123'
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True
        assert data['role'] == 'user'
    
    def test_user_login_invalid_password(self, client):
        """Test login fails with incorrect password"""
        # Create user
        with app.app_context():
            user = User(
                name='John Doe',
                email='john@legalgpt.com',
                password=generate_password_hash('correctpass'),
                role='user'
            )
            db.session.add(user)
            db.session.commit()
        
        # Try login with wrong password
        response = client.post('/login',
            data=json.dumps({
                'email': 'john@legalgpt.com',
                'password': 'wrongpass'
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == False
        assert 'Invalid' in data['message']
    
    def test_user_login_nonexistent_user(self, client):
        """Test login fails for non-existent user"""
        response = client.post('/login',
            data=json.dumps({
                'email': 'nonexistent@legalgpt.com',
                'password': 'anypass'
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == False
    
    def test_password_hashing(self):
        """Test password is properly hashed"""
        password = "test_password_123"
        hashed = generate_password_hash(password)
        
        # Hashed should not equal plain text
        assert hashed != password
        
        # Check should verify
        assert check_password_hash(hashed, password)
        assert not check_password_hash(hashed, "wrong_password")


class TestUserModel:
    """Test suite for User database model"""
    
    def test_user_model_creation(self, client):
        """Test creating a user model instance"""
        with app.app_context():
            user = User(
                name='Test User',
                email='test@legalgpt.com',
                password=generate_password_hash('password123'),
                role='user'
            )
            db.session.add(user)
            db.session.commit()
            
            # Retrieve and verify
            retrieved = User.query.filter_by(email='test@legalgpt.com').first()
            assert retrieved is not None
            assert retrieved.name == 'Test User'
            assert retrieved.role == 'user'
            assert retrieved.created_at is not None
    
    def test_user_default_role(self, client):
        """Test user defaults to 'user' role"""
        with app.app_context():
            user = User(
                name='Test User',
                email='test@legalgpt.com',
                password='hashed_pass'
            )
            db.session.add(user)
            db.session.commit()
            
            retrieved = User.query.filter_by(email='test@legalgpt.com').first()
            assert retrieved.role == 'user'
    
    def test_user_admin_role(self, client):
        """Test creating admin user"""
        with app.app_context():
            admin = User(
                name='Admin User',
                email='admin@legalgpt.com',
                password='hashed_pass',
                role='admin'
            )
            db.session.add(admin)
            db.session.commit()
            
            retrieved = User.query.filter_by(email='admin@legalgpt.com').first()
            assert retrieved.role == 'admin'
    
    def test_email_uniqueness_constraint(self, client):
        """Test email uniqueness constraint"""
        with app.app_context():
            user1 = User(
                name='User One',
                email='duplicate@legalgpt.com',
                password='pass1'
            )
            user2 = User(
                name='User Two',
                email='duplicate@legalgpt.com',
                password='pass2'
            )
            
            db.session.add(user1)
            db.session.commit()
            
            db.session.add(user2)
            with pytest.raises(Exception):  # SQLAlchemy raises IntegrityError
                db.session.commit()


class TestRoleBasedAccess:
    """Test suite for role-based access control"""
    
    def test_admin_role_check(self, client):
        """Test admin role identification"""
        with app.app_context():
            admin = User(
                name='Admin',
                email='admin@test.com',
                password='pass',
                role='admin'
            )
            user = User(
                name='User',
                email='user@test.com',
                password='pass',
                role='user'
            )
            db.session.add(admin)
            db.session.add(user)
            db.session.commit()
            
            admin_user = User.query.filter_by(role='admin').first()
            regular_user = User.query.filter_by(role='user').first()
            
            assert admin_user.role == 'admin'
            assert regular_user.role == 'user'
            assert admin_user.role != regular_user.role


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
