# Contributing to LegalGPT

Thank you for your interest in contributing to LegalGPT! This document provides guidelines and instructions for contributing.

## Code of Conduct

- Be respectful and inclusive
- Focus on constructive feedback
- Respect intellectual property rights
- Follow legal and ethical guidelines

## Getting Started

### 1. Fork & Clone

```bash
# Fork the repository on GitHub
git clone https://github.com/YOUR_USERNAME/LegalGPT.git
cd LegalGPT
```

### 2. Create a Feature Branch

```bash
git checkout -b feature/your-feature-name
```

### 3. Set Up Development Environment

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install development dependencies
pip install pytest pytest-cov black flake8
```

### 4. Make Your Changes

Follow the guidelines below for code style and quality.

## Development Guidelines

### Code Style

- **Python**: Follow PEP 8
- **Naming**: Use descriptive names (not `x`, `temp`, etc.)
- **Comments**: Add docstrings to functions and classes
- **Length**: Keep functions focused and under 50 lines where possible

### Format Python Code

```bash
# Auto-format with black
black *.py

# Check style with flake8
flake8 *.py --max-line-length=100
```

### Example Function Documentation

```python
def query(self, question: str, user_id: int) -> str:
    """
    Query the RAG engine with a legal question.
    
    Args:
        question (str): The legal question to answer
        user_id (int): The user ID for document isolation
    
    Returns:
        str: The AI-generated legal answer
    
    Raises:
        ValueError: If question is empty
        Exception: If ChromaDB is unavailable (falls back to direct LLM)
    
    Example:
        >>> rag = RAGEngine()
        >>> answer = rag.query("What are NDA terms?", user_id=1)
    """
    # Implementation
```

## Testing Requirements

### Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_rag_engine.py -v

# Run with coverage
pytest tests/ --cov=. --cov-report=html
```

### Writing Tests

1. **Test Location**: `tests/test_*.py` files
2. **Test Classes**: Group related tests with `TestClassName`
3. **Test Methods**: Start with `test_` prefix
4. **Fixtures**: Use pytest fixtures for setup/teardown

### Test Naming Convention

```python
# Format: test_[what_is_being_tested]_[expected_behavior]

def test_login_success_with_valid_credentials():
    """Test that login succeeds with correct password"""
    
def test_login_fails_with_invalid_password():
    """Test that login fails with incorrect password"""
    
def test_pdf_generation_creates_valid_file():
    """Test that PDF generation creates a file"""
```

### Coverage Requirements

Aim for >80% code coverage:

```bash
# Generate coverage report
pytest --cov=. --cov-report=html
# View in htmlcov/index.html
```

## Commit Guidelines

### Commit Message Format

```
type(scope): short description (50 chars max)

Longer explanation (72 chars per line):
- What changed
- Why it changed
- How to test it

Fixes #123
```

### Types

- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation
- `test`: Tests
- `refactor`: Code refactoring
- `style`: Code style (formatting, etc.)

### Examples

```
feat(rag): add hybrid retrieval with BM25

- Implements BM25 + semantic search
- Improves recall for rare legal terms
- Maintains backward compatibility

Fixes #456

---

fix(auth): prevent session fixation attack

Users can now only have one active session

---

docs(readme): update installation steps

Added Python 3.12 compatibility note
```

## Pull Request Process

### Before Submitting

1. **Update Tests**: Add/update tests for your changes
2. **Ensure Tests Pass**: `pytest tests/ -v`
3. **Check Coverage**: `pytest --cov=.`
4. **Format Code**: `black *.py && flake8 *.py`
5. **Update Docs**: Update README/ARCHITECTURE.md if needed

### Submitting PR

1. **Title**: Clear, descriptive title
2. **Description**: Use the PR template
3. **Linked Issues**: Reference related issues (#123)
4. **Screenshots**: For UI changes, include screenshots
5. **Breaking Changes**: Clearly mark any breaking changes

### PR Template

```markdown
## Description
Brief description of changes

## Related Issue
Fixes #123

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Added/updated tests
- [ ] Tests pass locally
- [ ] Tested on Windows/macOS/Linux

## Checklist
- [ ] Code follows style guide
- [ ] Comments added for complex logic
- [ ] Documentation updated
- [ ] No new warnings generated
- [ ] Tests pass (pytest)
- [ ] Coverage >80%
```

## Areas for Contribution

### High Priority

- [ ] **MCP Integration** - Implement Model Context Protocol
- [ ] **Agentic Framework** - Add agent-based workflows
- [ ] **Observability** - Logging, metrics, tracing
- [ ] **Advanced Guardrails** - Output validation, safety checks
- [ ] **Multi-Agent System** - Specialized agents
- [ ] **UI Improvements** - Better frontend
- [ ] **Mobile Support** - React Native app

### Medium Priority

- [ ] **Database Optimization** - Query performance
- [ ] **Caching** - Redis integration
- [ ] **API Documentation** - Swagger/OpenAPI
- [ ] **Deployment Guides** - Docker, Kubernetes
- [ ] **Internationalization** - Multi-language support
- [ ] **Legal Templates** - More document types

### Good First Issues

- Documentation improvements
- Code comments and docstrings
- Bug fixes
- Test coverage improvements
- Error message improvements

## Feature Request Process

1. Check existing issues to avoid duplicates
2. Create GitHub issue with template
3. Include:
   - Problem statement
   - Proposed solution
   - Use cases
   - Legal implications (if applicable)

## Bug Report Process

1. Check existing issues
2. Create GitHub issue with bug template
3. Include:
   - Steps to reproduce
   - Expected behavior
   - Actual behavior
   - Environment (OS, Python version, etc.)
   - Error logs

## Documentation Contributions

### Update README

```markdown
- Keep it concise and user-friendly
- Include examples
- Link to detailed docs (ARCHITECTURE.md, CONCEPTS.md)
```

### Update ARCHITECTURE.md

```markdown
- Add diagrams for complex systems
- Document data flow
- Update component descriptions
- Include migration guides
```

### Update CONCEPTS.md

```markdown
- Explain AI/ML concepts clearly
- Include code examples
- Link to implementations
- Note current vs. future state
```

## Review Process

### What Reviewers Look For

1. **Code Quality**: Readability, style, efficiency
2. **Testing**: Sufficient coverage, edge cases
3. **Documentation**: Comments, docstrings, docs
4. **Security**: No vulnerabilities, input validation
5. **Performance**: No major regression
6. **Compatibility**: No breaking changes
7. **Legal**: Compliance with legal domain

### Responding to Feedback

- Be open to suggestions
- Ask clarifying questions
- Propose alternatives if you disagree
- Update PR with changes
- Request re-review after changes

## Release Process

1. Create release branch: `release/v0.2.0`
2. Update version numbers
3. Update CHANGELOG
4. Create release notes
5. Merge to main & tag
6. Publish to PyPI (if applicable)

## Local Development Setup

### IDE Setup (VS Code)

```json
// .vscode/settings.json
{
  "python.linting.enabled": true,
  "python.linting.pylintEnabled": true,
  "python.formatting.provider": "black",
  "[python]": {
    "editor.formatOnSave": true,
    "editor.codeActionsOnSave": {
      "source.fixAll": true
    }
  }
}
```

### Pre-commit Hooks (Optional)

```bash
# Install pre-commit
pip install pre-commit

# Create .pre-commit-config.yaml
# Run before committing
pre-commit run --all-files
```

## Questions?

- Check existing GitHub discussions
- Read ARCHITECTURE.md for design
- Read CONCEPTS.md for AI/ML concepts
- Open a GitHub issue for clarification

## Code Review Checklist

Before submitting for review:

- [ ] Tests written and passing
- [ ] Code formatted with black
- [ ] No style warnings from flake8
- [ ] Docstrings added
- [ ] README/docs updated
- [ ] No console.log/debug statements
- [ ] No hardcoded credentials
- [ ] Commit messages clear
- [ ] PR description complete
- [ ] Related issues linked

## Thank You!

Your contributions help make LegalGPT better. We appreciate your effort and dedication to legal AI innovation!

---

**Happy Contributing!** 🎉

Last Updated: April 2026
