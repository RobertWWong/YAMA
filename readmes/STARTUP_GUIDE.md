# YAMA Startup Guide

## Quick Start (One Command)

```bash
./scripts/startup.sh
```

This script automatically:
1. ✅ Checks/creates `.env` file
2. ✅ Generates `SECRET_KEY` if needed
3. ✅ Starts PostgreSQL + Redis (Docker)
4. ✅ Installs dependencies with mise
5. ✅ Runs database migrations
6. ✅ Starts FastAPI server with hot reload

---

## What You'll See

```
🚀 Starting YAMA...
🐳 Starting PostgreSQL and Redis...
⏳ Waiting for PostgreSQL...
📦 Installing dependencies...
🗄️  Running database migrations...
✨ Starting FastAPI server...

Server running at: http://0.0.0.0:8000
API Documentation: http://0.0.0.0:8000/docs
ReDoc: http://0.0.0.0:8000/redoc
Health check: http://0.0.0.0:8000/health
Chatroom test: http://0.0.0.0:8000/chatroom

Auth Endpoints:
  POST /api/v1/auth/register
  POST /api/v1/auth/login
  POST /api/v1/auth/refresh
  GET  /api/v1/auth/me

Press Ctrl+C to stop
```

---

## Access Points

### Interactive API Documentation
- **Swagger UI**: http://localhost:8000/docs
  - Try out endpoints directly in browser
  - See request/response schemas
  - Test authentication flow

- **ReDoc**: http://localhost:8000/redoc
  - Clean, readable documentation
  - Better for reference

### Health Check
- **Endpoint**: http://localhost:8000/health
- **Response**: `{"status": "healthy"}`

### WebSocket Test
- **Endpoint**: http://localhost:8000/chatroom
- **Purpose**: Test WebSocket connections

---

## Testing Auth Flow

### Option 1: Automated Test Script
```bash
# Terminal 1: Server should be running
./scripts/startup.sh

# Terminal 2: Run test
mise exec -- python test_auth_flow.py
```

**Test Flow**:
1. ✅ Register new user
2. ✅ Login with credentials
3. ✅ Access protected endpoint
4. ✅ Refresh access token
5. ✅ Reject invalid token

---

### Option 2: Manual Testing (Swagger UI)

1. **Open Swagger UI**: http://localhost:8000/docs

2. **Register User**:
   - Click `POST /api/v1/auth/register`
   - Click "Try it out"
   - Enter:
     ```json
     {
       "email": "test@example.com",
       "password": "SecurePass123!",
       "display_name": "Test User"
     }
     ```
   - Click "Execute"
   - Should return 201 with user profile

3. **Login**:
   - Click `POST /api/v1/auth/login`
   - Click "Try it out"
   - Enter:
     ```json
     {
       "email": "test@example.com",
       "password": "SecurePass123!"
     }
     ```
   - Click "Execute"
   - Copy the `access_token` from response

4. **Authorize**:
   - Click the "Authorize" button (top right)
   - Enter: `Bearer <access_token>`
   - Click "Authorize"

5. **Get Profile**:
   - Click `GET /api/v1/auth/me`
   - Click "Try it out"
   - Click "Execute"
   - Should return your user profile

---

### Option 3: Manual Testing (curl)

```bash
# 1. Register
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "SecurePass123!",
    "display_name": "Test User"
  }'

# 2. Login (save the access_token)
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "SecurePass123!"
  }'

# 3. Get profile (replace <access_token>)
curl -X GET http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer <access_token>"

# 4. Refresh token (replace <refresh_token>)
curl -X POST http://localhost:8000/api/v1/auth/refresh \
  -H "Content-Type: application/json" \
  -d '{
    "refresh_token": "<refresh_token>"
  }'
```

---

## Manual Setup (Alternative)

If you prefer manual control:

```bash
# 1. Start databases
docker-compose up -d

# 2. Create .env (if needed)
cp .env.example .env

# 3. Generate SECRET_KEY
openssl rand -hex 32
# Copy output and set in .env: SECRET_KEY=<output>

# 4. Install dependencies
mise exec -- pip install -r requirements.txt

# 5. Run migrations
./scripts/migrate.sh upgrade

# 6. Start server
mise exec -- uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

---

## Troubleshooting

### Port Already in Use
```bash
# Check what's using port 8000
lsof -i :8000

# Kill the process
kill -9 <PID>

# Or use different port
mise exec -- uvicorn app.main:app --port 8001 --reload
```

### Database Connection Error
```bash
# Check if PostgreSQL is running
docker ps | grep postgres

# Restart containers
docker-compose restart

# Check logs
docker-compose logs postgres
```

### Migration Errors
```bash
# Check current migration version
./scripts/migrate.sh current

# View migration history
./scripts/migrate.sh history

# Reset database (CAUTION: deletes all data)
docker-compose down -v
docker-compose up -d
./scripts/migrate.sh upgrade
```

### mise Not Found
```bash
# Install mise
curl https://mise.run | sh

# Or via package manager
brew install mise  # macOS

# Add to shell (required for auto-activation)
echo 'eval "$(mise activate bash)"' >> ~/.bashrc  # or ~/.zshrc
source ~/.bashrc
```

### Dependencies Not Installing
```bash
# Update pip
mise exec -- pip install --upgrade pip

# Clear cache and reinstall
mise exec -- pip cache purge
mise exec -- pip install -r requirements.txt
```

---

## Stopping the Server

### Stop FastAPI
- Press `Ctrl+C` in the terminal running the server

### Stop Databases
```bash
# Stop containers (keeps data)
docker-compose stop

# Stop and remove containers (keeps data)
docker-compose down

# Stop and remove everything including data (CAUTION)
docker-compose down -v
```

---

## Development Workflow

### Making Changes

1. **Modify code** (FastAPI auto-reloads)
2. **Test changes** in Swagger UI or with curl
3. **Run tests**: `mise exec -- pytest`
4. **Commit changes**: `git add . && git commit -m "Description"`

### Database Changes

1. **Modify models** in `app/db/models/`
2. **Generate migration**: `./scripts/migrate.sh generate "Description"`
3. **Review migration** in `alembic/versions/`
4. **Apply migration**: `./scripts/migrate.sh upgrade`
5. **Test rollback**: `./scripts/migrate.sh downgrade`
6. **Re-apply**: `./scripts/migrate.sh upgrade`

---

## Next Steps

### Phase 2: WebSocket Connection Management

Once you're comfortable with the auth flow, move to Phase 2:

1. **WebSocket endpoint** with JWT authentication
2. **Redis pub/sub** for message routing
3. **Connection tracking** per user
4. **Multi-device support**

See `readmes/PHASE_1_COMPLETE.md` for detailed next steps.

---

## Resources

- **Project Context**: `.amazonq/rules/project-context.md`
- **Auth Strategy**: `.amazonq/rules/auth-strategy.md`
- **Testing Strategy**: `.amazonq/rules/testing-strategy.md`
- **Developer Guide**: `readmes/DEVELOPERS.md`
- **Schema Documentation**: `readmes/SCHEMA.md`
- **Phase 1 Complete**: `readmes/PHASE_1_COMPLETE.md`
