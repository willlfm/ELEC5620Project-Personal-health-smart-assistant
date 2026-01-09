# Testing Guide

## Overview

This project uses pytest for automated testing. Tests are automatically executed via GitHub Actions whenever you push code or create a Pull Request.

## Running Tests Locally

### 1. Install Dependencies

```bash
uv pip install -r requirements.txt
```

### 2. Run All Tests

```bash
pytest
```

### 3. Run Tests with Verbose Output

```bash
pytest -v
```

### 4. Run Specific Test Files

```bash
pytest tests/test_main.py
pytest tests/test_app_main.py
```

### 5. Run Specific Test Functions

```bash
pytest tests/test_main.py::test_health_check
```

### 6. Run Tests with Coverage Report

```bash
pytest --cov=app --cov=agent --cov-report=html
```

Coverage reports can be viewed in `htmlcov/index.html`.

### 7. Run Tests with Minimal Output

```bash
pytest -q
```

## Test Structure

```
tests/
├── __init__.py           # Test package initialization
├── conftest.py           # pytest fixtures and configuration
├── test_main.py          # AI Health & Fitness Agent API tests
├── test_app_main.py      # Health Assistant API tests (with authentication)
├── test_hashing.py       # Hashing utility tests
├── test_models.py        # Database model tests
└── test_schemas.py       # Pydantic schema tests
```

## Test Coverage

### 1. API Endpoint Tests (`test_main.py`, `test_app_main.py`)
- ✅ Health check endpoints
- ✅ User registration/login
- ✅ JWT authentication
- ✅ Diet Agent API
- ✅ Exercise Agent API

### 2. Authentication & Security Tests (`test_hashing.py`)
- ✅ Password hashing
- ✅ Password verification
- ✅ JWT token generation and decoding

### 3. Database Model Tests (`test_models.py`)
- ✅ User model creation
- ✅ HealthRecord model creation
- ✅ Unique constraint testing

### 4. Schema Validation Tests (`test_schemas.py`)
- ✅ Pydantic schema validation
- ✅ Email format validation
- ✅ Required/optional field validation

## GitHub Actions CI/CD

### Automated Test Workflows

This project uses two GitHub Actions workflows:

#### 1. Test Workflow (`.github/workflows/test.yml`)
- **Triggers**: Push or PR to `main` or `develop` branches
- **Test Environments**: Python 3.10, 3.11, 3.12
- **Actions**:
  - Install dependencies
  - Run pytest
  - Generate coverage reports (Python 3.11 only)

#### 2. Lint Workflow (`.github/workflows/lint.yml`)
- **Triggers**: Push or PR to `main` or `develop` branches
- **Actions**:
  - Black (code formatting check)
  - isort (import sorting check)
  - flake8 (code style enforcement)

### Checking Workflow Status

You can view workflow execution status in the "Actions" tab of your GitHub repository.

## Writing Tests

### Adding New Tests

1. Create a file in `tests/` directory with `test_*.py` format
2. Test functions must start with `test_`
3. Use pytest fixtures (see conftest.py)

Example:
```python
def test_new_feature(client_with_db):
    """Test description"""
    response = client_with_db.get("/new-endpoint")
    assert response.status_code == 200
    assert "expected_key" in response.json()
```

### Available Fixtures

- `test_db`: In-memory SQLite database for testing
- `client_with_db`: Test client with database connection
- `main_client`: Test client for AI Agent API
- `sample_user_data`: Sample user data
- `sample_health_record_data`: Sample health record data

## Troubleshooting

### When Tests Fail

1. **Dependency Issues**: Re-run `uv pip install -r requirements.txt`
2. **Database Issues**: Tests use in-memory SQLite, so no MySQL setup is required
3. **Environment Variables**: Required environment variables are automatically set in conftest.py

### Skipping Specific Tests

```python
@pytest.mark.skip(reason="Not yet implemented")
def test_future_feature():
    pass
```

## Best Practices

1. ✅ Each test should be independent
2. ✅ Test names should be clear and descriptive
3. ✅ Use Given-When-Then pattern
4. ✅ Test one thing per test function
5. ✅ Use mocking appropriately (external APIs, Agents, etc.)

## References

- [pytest Official Documentation](https://docs.pytest.org/)
- [FastAPI Testing](https://fastapi.tiangolo.com/tutorial/testing/)
- [GitHub Actions Documentation](https://docs.github.com/en/actions)

