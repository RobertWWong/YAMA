# Testing Guide

## Quick Start

```bash
# Run all tests (with environment setup)
./scripts/test.sh

# Run specific test group
./scripts/test.sh unit        # Unit tests only
./scripts/test.sh auth        # Auth tests only
./scripts/test.sh e2e         # End-to-end tests

# Skip environment setup (if already done)
./scripts/test.sh all skip_setup
```

---

## Test Groups

### 1. Unit Tests (`unit`)
**Command**: `./scripts/test.sh unit`

Runs all pytest unit tests:
- Auth service tests
- JWT token tests
- Password hashing tests
- Dependencies tests

**No server required** - tests use mocked dependencies.

**Example output**:
```
🧪 Running unit tests (pytest)...

tests/test_auth/test_jwt_auth.py::test_register_user PASSED
tests/test_auth/test_jwt_auth.py::test_authenticate_user PASSED
tests/test_auth/test_security_password_jwt.py::test_hash_password PASSED
...
```

---

### 2. Auth Tests (`auth`)
**Command**: `./scripts/test.sh auth`

Runs only auth-related unit tests:
- `tests/test_auth/test_jwt_auth.py`
- `tests/test_auth/test_security_password_jwt.py`
- `tests/test_auth/test_dependencies.py`

**No server required**.

---

### 3. End-to-End Tests (`e2e`)
**Command**: `./scripts/test.sh e2e`

Runs end-to-end auth flow test (`test_auth_flow.py`):
1. Register new user
2. Login with credentials
3. Access protected endpoint
4. Refresh access token
5. Test invalid token rejection

**Server required** - script will prompt you to start server first.

**Workflow**:
```bash
# Terminal 1: Start server
mise exec -- uvicorn app.main:app --reload

# Terminal 2: Run e2e tests
./scripts/test.sh e2e
```

---

### 4. All Tests (`all`)
**Command**: `./scripts/test.sh` or `./scripts/test.sh all`

Runs:
1. All unit tests (pytest)
2. End-to-end tests (requires server)

Script will pause and prompt you to start the server before running e2e tests.

---

## Environment Setup

The test script automatically:
1. ✅ Creates `.env` if missing
2. ✅ Generates `SECRET_KEY`
3. ✅ Starts PostgreSQL + Redis (Docker)
4. ✅ Installs dependencies
5. ✅ Runs database migrations

**Skip setup** (if environment already ready):
```bash
./scripts/test.sh unit skip_setup
```

---

## Manual Testing

### Run pytest directly
```bash
# All tests
mise exec -- pytest

# Specific file
mise exec -- pytest tests/test_auth/test_jwt_auth.py

# Specific test
mise exec -- pytest tests/test_auth/test_jwt_auth.py::test_register_user

# With coverage
mise exec -- pytest --cov=app --cov-report=html

# Verbose
mise exec -- pytest -v

# Stop on first failure
mise exec -- pytest -x
```

### Run e2e test directly
```bash
# Terminal 1: Start server
mise exec -- uvicorn app.main:app --reload

# Terminal 2: Run test
mise exec -- python test_auth_flow.py
```

---

## PyCharm Integration

### Setup pytest in PyCharm

1. **Open Settings**: `File > Settings > Tools > Python Integrated Tools`
2. **Set Test Runner**: Select "pytest"
3. **Click OK**

### Run Tests in PyCharm

**Option 1: Right-click method**
- Right-click on test file or function
- Select "Run 'pytest in test_...'"

**Option 2: Gutter icons**
- Click green play button next to test function
- Click green play button next to test class

**Option 3: Run Configuration**
1. `Run > Edit Configurations`
2. Click `+` > `Python tests > pytest`
3. Configure:
   - **Target**: `tests/` (for all tests) or specific file
   - **Python interpreter**: Select mise-managed Python
   - **Working directory**: Project root
4. Click OK
5. Run with `Shift+F10` or toolbar button

### Debug Tests in PyCharm
- Right-click test > "Debug 'pytest in test_...'"
- Or click debug icon (bug) next to test
- Set breakpoints by clicking line numbers

### View Coverage in PyCharm
1. Right-click `tests/` folder
2. Select "Run 'pytest in tests' with Coverage"
3. Coverage report appears in bottom panel
4. Green/red highlights show covered/uncovered lines

---

## Test Database

Tests use a **separate database** (`yama_test`) to avoid affecting dev data.

### Setup Test Database
```bash
# One-time setup
bash setup_test_db.sh
```

### Manual Test DB Access
```bash
PGPASSWORD=yama_dev psql -h localhost -p 5434 -U yama -d yama_test
```

### Reset Test Database
```bash
# Drop and recreate
docker-compose down -v
docker-compose up -d
bash setup_test_db.sh
```

---

## Writing Tests

### Unit Test Example
```python
import pytest
from app.auth.security_password_jwt import hash_password, verify_password

def test_password_hashing():
    """Test password hashing and verification."""
    password = "SecurePassword123!"
    hashed = hash_password(password)
    
    assert hashed != password
    assert verify_password(password, hashed)
    assert not verify_password("WrongPassword", hashed)
```

### Async Test Example
```python
import pytest
from app.auth.jwt_auth import JWTAuthService

@pytest.mark.asyncio
async def test_register_user(db_session):
    """Test user registration."""
    user = await JWTAuthService.register_user(
        email="test@example.com",
        password="SecurePass123!",
        display_name="Test User",
        db=db_session
    )
    
    assert user.email == "test@example.com"
    assert user.password_hash is not None
    assert user.is_active is True
```

### Using Fixtures
```python
import pytest
from app.db.models import User

@pytest.fixture
def mock_user():
    """Create mock user for testing."""
    return User(
        firebase_uid="test-user-123",
        email="test@example.com",
        display_name="Test User",
        is_active=True
    )

def test_with_fixture(mock_user):
    """Test using fixture."""
    assert mock_user.email == "test@example.com"
```

---

## Continuous Integration (Future)

### GitHub Actions Example
```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_USER: yama
          POSTGRES_PASSWORD: yama_dev
          POSTGRES_DB: yama_test
        ports:
          - 5434:5432
      
      redis:
        image: redis:7
        ports:
          - 6379:6379
    
    steps:
      - uses: actions/checkout@v3
      
      - name: Install mise
        run: curl https://mise.run | sh
      
      - name: Setup Python
        run: mise install
      
      - name: Install dependencies
        run: mise exec -- pip install -r requirements.txt
      
      - name: Run migrations
        run: ./scripts/migrate.sh upgrade
      
      - name: Run tests
        run: mise exec -- pytest --cov=app --cov-report=xml
      
      - name: Upload coverage
        uses: codecov/codecov-action@v3
```

---

## Troubleshooting

### Tests Fail with "No module named 'app'"
```bash
# Make sure you're in project root
cd /path/to/YAMA

# Run with mise
mise exec -- pytest
```

### Database Connection Errors
```bash
# Check if PostgreSQL is running
docker ps | grep postgres

# Restart containers
docker-compose restart

# Check logs
docker-compose logs postgres
```

### "Target database is not up to date"
```bash
# Run migrations
./scripts/migrate.sh upgrade
```

### E2E Tests Hang
**Cause**: Server not running

**Solution**: Start server in separate terminal:
```bash
mise exec -- uvicorn app.main:app --reload
```

### Tests Pass Locally but Fail in PyCharm
**Cause**: PyCharm using wrong Python interpreter

**Solution**:
1. `File > Settings > Project > Python Interpreter`
2. Select mise-managed Python (`.venv/bin/python`)
3. Click OK

---

## Test Coverage

### Generate Coverage Report
```bash
# HTML report
mise exec -- pytest --cov=app --cov-report=html

# View report
open htmlcov/index.html
```

### Coverage Goals
- **Phase 1**: 80%+ coverage for auth module
- **Phase 2**: 70%+ coverage for WebSocket/messaging
- **Phase 3**: 75%+ overall coverage
- **Phase 4**: 80%+ overall coverage

---

## Best Practices

1. **Write tests first** (TDD) when possible
2. **One assertion per test** (or closely related assertions)
3. **Use descriptive test names** (`test_register_user_with_duplicate_email`)
4. **Mock external dependencies** (Redis, S3, external APIs)
5. **Use fixtures** for reusable test data
6. **Test edge cases** (empty strings, None, invalid data)
7. **Test error handling** (exceptions, validation errors)
8. **Keep tests fast** (mock slow operations)
9. **Clean up after tests** (use fixtures with teardown)
10. **Document complex tests** (docstrings explaining what's tested)

---

## Resources

- **pytest docs**: https://docs.pytest.org/
- **pytest-asyncio**: https://pytest-asyncio.readthedocs.io/
- **Testing FastAPI**: https://fastapi.tiangolo.com/tutorial/testing/
- **Testing Strategy**: `.amazonq/rules/testing-strategy.md`
