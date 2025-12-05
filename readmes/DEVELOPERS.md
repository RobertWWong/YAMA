# Developer Guide

## Environment Setup (mise)

This project uses [mise](https://mise.jdx.dev/) for managing Python and Go versions automatically.

### Installation

```bash
# macOS/Linux
curl https://mise.run | sh

# Or via package manager
brew install mise  # macOS
```

### Usage

```bash
# mise automatically activates when you cd into the project directory
cd /path/to/YAMA

# Verify versions are correct
mise current
# Should show: python 3.12, go 1.22, uv latest

# Install dependencies (mise auto-creates .venv)
pip install -r requirements.txt

# Run commands (mise auto-activates .venv)
alembic upgrade head
uvicorn app.main:app --reload
```

### Configuration

The `.mise.toml` file defines:
- **Python 3.12** - Required for FastAPI async features
- **Go 1.22** - For future Go services
- **uv** - Fast Python package installer
- **Auto venv** - Creates `.venv` automatically

### Benefits

- No manual `source .venv/bin/activate` needed
- Consistent Python/Go versions across team
- Auto-switches versions per project
- Works with shell integration (add to `.bashrc`/`.zshrc`):
  ```bash
  eval "$(mise activate bash)"  # or zsh, fish
  ```

---

## Quick Start

### Option 1: Use Startup Script (Recommended)
```bash
./scripts/startup.sh
```

This script will:
1. Start PostgreSQL and Redis (Docker)
2. Install dependencies with mise
3. Run database migrations
4. Start FastAPI server with hot reload

### Option 2: Manual Steps
```bash
# Start databases
docker-compose up -d

# Install dependencies
mise exec -- pip install -r requirements.txt

# Run migrations
./scripts/migrate.sh upgrade

# Start server
mise exec -- uvicorn app.main:app --reload
```

### Access Points
- **API Docs (Swagger)**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health
- **Chatroom Test**: http://localhost:8000/chatroom

---

## Authentication & Testing

### Testing Auth Flow

**End-to-End Test Script:**
```bash
# Terminal 1: Start server
mise exec -- uvicorn app.main:app --reload

# Terminal 2: Run test
mise exec -- python test_auth_flow.py
```

**Manual Testing with curl:**
```bash
# 1. Register
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"SecurePass123!","display_name":"Test User"}'

# 2. Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"SecurePass123!"}'

# 3. Get profile (use access_token from login)
curl -X GET http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer <access_token>"

# 4. Refresh token
curl -X POST http://localhost:8000/api/v1/auth/refresh \
  -H "Content-Type: application/json" \
  -d '{"refresh_token":"<refresh_token>"}'
```

### Using Access Tokens in Code

When testing protected endpoints or using authentication dependencies:

```python
from fastapi.security import HTTPAuthorizationCredentials
from app.auth.jwt_auth import JWTAuthService

# 1. Register/login user and generate tokens
user = await JWTAuthService.register_user(
    "user@example.com", "password123", "Test User", db_session
)
tokens = JWTAuthService.generate_tokens(user.firebase_uid)

# 2. Create credentials object (simulates: Authorization: Bearer <token>)
credentials = HTTPAuthorizationCredentials(
    scheme="Bearer",
    credentials=tokens["access_token"]
)

# 3. Use with authentication dependencies
from app.auth.dependencies import get_current_user
current_user = await get_current_user(credentials, db_session)
```

**In HTTP requests:**
```bash
# Using curl
curl -H "Authorization: Bearer <access_token>" http://localhost:8000/api/v1/users/me

# Using httpie
http GET localhost:8000/api/v1/users/me Authorization:"Bearer <access_token>"
```

### Running Tests

```bash
# Run all tests
mise exec -- pytest

# Run specific test file
mise exec -- pytest tests/test_auth/test_jwt_auth.py

# Run with coverage
mise exec -- pytest --cov=app --cov-report=html

# Run verbose
mise exec -- pytest -v
```

**Test Database Setup:**
```bash
# One-time setup (creates yama_test database)
bash setup_test_db.sh
```

Tests use a **separate test database** (`yama_test`) to avoid affecting dev data.

---

## API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Create new user
- `POST /api/v1/auth/login` - Get access tokens
- `POST /api/v1/auth/refresh` - Refresh access token
- `GET /api/v1/auth/me` - Get current user profile

### Health & Docs
- `GET /health` - Health check
- `GET /docs` - Swagger UI (interactive)
- `GET /redoc` - ReDoc documentation
- `GET /chatroom` - WebSocket test UI

---

## Database Access

### Via Terminal (psql)
```bash
# Connect to PostgreSQL
PGPASSWORD=yama_dev psql -h localhost -p 5434 -U yama -d yama

# List tables
PGPASSWORD=yama_dev psql -h localhost -p 5434 -U yama -d yama -c "\dt"

# View table schema
PGPASSWORD=yama_dev psql -h localhost -p 5434 -U yama -d yama -c "\d+ users"
```

### Via DB Client (DBeaver, TablePlus, pgAdmin, etc.)
```
Host:     localhost
Port:     5434
Database: yama
Username: yama
Password: yama_dev
```

## Database Migrations (Alembic)

### Common Commands

**Using helper script (recommended):**
```bash
# Generate a new migration after model changes
./scripts/migrate.sh generate "Description of changes"

# Apply all pending migrations
./scripts/migrate.sh upgrade

# Rollback one migration
./scripts/migrate.sh downgrade

# View migration history
./scripts/migrate.sh history

# View current migration version
./scripts/migrate.sh current
```

**Direct alembic commands:**
```bash
.venv/bin/alembic revision --autogenerate -m "Description of changes"
.venv/bin/alembic upgrade head
.venv/bin/alembic downgrade -1
.venv/bin/alembic history
.venv/bin/alembic current
```

### Migration Best Practices

#### 1. Always Review Auto-Generated Migrations
Alembic's `--autogenerate` is smart but not perfect. Always review the generated migration file before applying:

```bash
# After generating migration
cat alembic/versions/<migration_id>_description.py
```

**Common issues to check:**
- Dropped tables/columns (might be unintended)
- Missing indexes on foreign keys
- Enum changes (requires special handling in PostgreSQL)

#### 2. Test Migrations Both Ways
Always test both upgrade AND downgrade:

```bash
# Apply migration
.venv/bin/alembic upgrade head

# Test rollback
.venv/bin/alembic downgrade -1

# Re-apply
.venv/bin/alembic upgrade head
```

#### 3. One Logical Change Per Migration
Keep migrations focused:
- ✅ Good: "Add user avatar field"
- ✅ Good: "Create messages table"
- ❌ Bad: "Add avatar, fix indexes, update enums"

#### 4. Never Edit Applied Migrations
Once a migration is applied (especially in production):
- **Never** modify the migration file
- Create a new migration to fix issues
- Exception: Local development only, no one else has applied it

#### 5. Handle Data Migrations Carefully
For migrations that transform data:

```python
def upgrade():
    # Schema change first
    op.add_column('users', sa.Column('full_name', sa.String(200)))
    
    # Data migration
    connection = op.get_bind()
    connection.execute(
        "UPDATE users SET full_name = display_name WHERE full_name IS NULL"
    )
    
    # Constraints after data is migrated
    op.alter_column('users', 'full_name', nullable=False)
```

#### 6. Enum Changes in PostgreSQL
PostgreSQL enums require special handling:

```python
# Don't use autogenerate for enum changes
# Manually write migrations like this:

def upgrade():
    # Add new enum value
    op.execute("ALTER TYPE message_type ADD VALUE 'voice'")

def downgrade():
    # Can't remove enum values in PostgreSQL
    # Must recreate the type (complex, avoid if possible)
    pass
```

#### 7. Use Batch Operations for SQLite (if testing)
If you ever test with SQLite:

```python
with op.batch_alter_table('users') as batch_op:
    batch_op.add_column(sa.Column('avatar', sa.String(512)))
```

### Migration Workflow

**When changing models:**

1. **Modify SQLAlchemy models** in `app/db/models/`
2. **Generate migration:**
   ```bash
   ./scripts/migrate.sh generate "Add user avatar field"
   ```
3. **Review generated file** in `alembic/versions/`
4. **Edit if needed** (add data migrations, fix issues)
5. **Test upgrade:**
   ```bash
   ./scripts/migrate.sh upgrade
   ```
6. **Verify in database:**
   ```bash
   PGPASSWORD=yama_dev psql -h localhost -p 5434 -U yama -d yama -c "\d+ users"
   ```
7. **Test downgrade:**
   ```bash
   ./scripts/migrate.sh downgrade
   ```
8. **Re-apply and commit:**
   ```bash
   ./scripts/migrate.sh upgrade
   git add alembic/versions/<new_file>.py app/db/models/
   git commit -m "Add user avatar field"
   ```

### Troubleshooting

**"Target database is not up to date"**
```bash
# Check current version
./scripts/migrate.sh current

# Check what's pending
./scripts/migrate.sh history

# Apply pending migrations
./scripts/migrate.sh upgrade
```

**"Can't locate revision"**
```bash
# Stamp database to specific version (use carefully!)
.venv/bin/alembic stamp head  # No script wrapper for this
```

**Start fresh (local dev only)**
```bash
# Drop all tables
docker-compose down -v
docker-compose up -d

# Re-run migrations
./scripts/migrate.sh upgrade
```
