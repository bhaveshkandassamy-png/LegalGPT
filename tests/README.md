# Testing Guide

## Overview

LegalGPT uses **pytest** for unit testing and integration testing. This guide explains how to run, write, and contribute tests.

## Quick Start

```bash
# Install test dependencies
pip install pytest pytest-cov

# Run all tests
pytest tests/ -v

# Run with coverage report
pytest tests/ --cov=. --cov-report=html
```

## Test Structure

```
tests/
├── __init__.py              # Pytest configuration & fixtures
├── test_auth.py            # Authentication tests
├── test_rag_engine.py      # RAG engine tests
└── test_doc_generator.py   # Document generation tests
```

## Test Suites

### 1. Authentication Tests (`test_auth.py`)

Tests user authentication, registration, and authorization.

```bash
pytest tests/test_auth.py -v
```

**Coverage:**
- User registration (success, duplicate email)
- User login (valid/invalid credentials)
- Password hashing & verification
- Session management
- Role-based access control

### 2. RAG Engine Tests (`test_rag_engine.py`)

Tests document indexing, retrieval, and query processing.

```bash
pytest tests/test_rag_engine.py -v
```

**Coverage:**
- RAG engine initialization
- Document loading & chunking
- Embedding generation
- Vector store creation & persistence
- Query processing
- Fallback mechanisms

### 3. Document Generator Tests (`test_doc_generator.py`)

Tests legal document generation.

```bash
pytest tests/test_doc_generator.py -v
```

**Coverage:**
- PDF generation (NDA, Contract, Letter, Rent Agreement)
- Custom details handling
- Error handling
- Multiple document types

## Running Specific Tests

```bash
# Run specific test class
pytest tests/test_auth.py::TestAuthentication -v

# Run specific test method
pytest tests/test_auth.py::TestAuthentication::test_user_registration_success -v

# Run tests matching pattern
pytest tests/ -k "login" -v
```

## Coverage Reports

### Generate HTML Coverage Report

```bash
pytest tests/ --cov=. --cov-report=html
```

This creates `htmlcov/index.html` - open in browser to see:
- Overall coverage percentage
- Per-file coverage
- Uncovered lines
- Branch coverage

### View Coverage in Terminal

```bash
pytest tests/ --cov=. --cov-report=term-missing
```

### Coverage Targets

| Component | Target | Current |
|-----------|--------|---------|
| app.py | 80% | TBD |
| rag_engine.py | 85% | TBD |
| doc_generator.py | 75% | TBD |
| **Overall** | **80%** | TBD |

## Writing Tests

### Test Structure

```python
import pytest
from app import app, db, User

class TestFeatureName:
    """Test suite for feature"""
    
    @pytest.fixture
    def setup(self):
        """Setup test environment"""
        # Initialization
        yield
        # Cleanup
    
    def test_specific_behavior(self, setup):
        """Test specific behavior"""
        # Arrange
        input_data = {"key": "value"}
        
        # Act
        result = function_under_test(input_data)
        
        # Assert
        assert result.status == "success"
```

### Fixtures

Common fixtures in `tests/__init__.py`:

```python
@pytest.fixture
def client():
    """Flask test client"""
    
@pytest.fixture
def init_db(client):
    """Initialize test database"""
    
@pytest.fixture
def sample_pdf_path(tmp_path):
    """Create sample PDF"""
```

### Assertions

```python
# Basic assertions
assert True
assert x == y
assert x != y
assert x > y

# Collections
assert "value" in list
assert len(list) == 5
assert {} == {}

# Exceptions
with pytest.raises(ValueError):
    function_that_raises()

# Response checks
assert response.status_code == 200
assert "success" in response.data
```

## Testing Best Practices

### 1. Isolation

Each test should be independent:

```python
def test_login_creates_session(client):
    # Don't depend on test_register() running first
    # Create test user directly
    with app.app_context():
        user = User(...)
        db.session.add(user)
        db.session.commit()
```

### 2. Clear Naming

Use descriptive test names:

```python
# Good
def test_login_succeeds_with_valid_credentials():

# Bad
def test_login():
```

### 3. Arrange-Act-Assert

Structure tests clearly:

```python
def test_document_generation():
    # Arrange
    details = {'party1': 'A', 'party2': 'B'}
    
    # Act
    result = generate_pdf(details)
    
    # Assert
    assert os.path.exists(result)
```

### 4. Avoid Hardcoding

Use fixtures and parametrization:

```python
# Good
@pytest.mark.parametrize("password,expected", [
    ("valid123", True),
    ("short", False),
])
def test_password_validation(password, expected):
    assert validate_password(password) == expected

# Bad
def test_passwords():
    assert validate_password("valid123") == True
    assert validate_password("short") == False
```

### 5. Mock External Dependencies

When testing with external services:

```python
from unittest.mock import patch

@patch('rag_engine.Ollama')
def test_query_fallback(mock_ollama):
    """Test fallback when Ollama unavailable"""
    mock_ollama.side_effect = ConnectionError()
    
    result = rag.query("test", user_id=1)
    assert "fallback" in result or result is not None
```

## CI/CD Integration

### GitHub Actions Example

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    - uses: actions/setup-python@v2
      with:
        python-version: 3.11
    
    - run: pip install -r requirements.txt
    - run: pip install pytest pytest-cov
    - run: pytest tests/ --cov=.
```

## Troubleshooting

### Import Errors

```
ModuleNotFoundError: No module named 'app'
```

Solution: Ensure `tests/` has `__init__.py` and paths are correct.

### Database Lock Error

```
sqlite3.OperationalError: database is locked
```

Solution: Use in-memory database in tests:

```python
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
```

### Ollama Connection Error

```
ConnectionError: Could not connect to Ollama
```

Solution: Skip tests requiring Ollama:

```python
@pytest.mark.skipif(not ollama_available(), reason="Ollama not running")
def test_requires_ollama():
    pass
```

## Test Checklist

Before committing:

- [ ] All tests pass: `pytest tests/ -v`
- [ ] Coverage >80%: `pytest --cov=.`
- [ ] No skipped tests (unless intentional)
- [ ] New features have tests
- [ ] Bug fixes include regression tests
- [ ] Code formatted: `black tests/`
- [ ] No debugging code (print, breakpoint)

## Continuous Improvement

Current gaps and TODOs:

- [ ] Integration tests (full user workflows)
- [ ] Load testing (concurrent users)
- [ ] Security testing (SQL injection, XSS)
- [ ] Performance testing (slow query detection)
- [ ] UI testing (Selenium)
- [ ] E2E testing (full application flows)

## Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [Flask Testing](https://flask.palletsprojects.com/testing/)
- [SQLAlchemy Testing](https://docs.sqlalchemy.org/tutorial/orm_data_manipulation.html)
- [Python Testing Best Practices](https://docs.python-guide.org/writing/tests/)

---

Last Updated: April 2026
