# YAMA
Yet Another Messaging App. Whatsapp clone POC using Python FastAPI, GO, Kafka, Redis, and PostgreSQL

## Quick Start

```bash
# One-command startup (recommended)
./scripts/startup.sh

# Or manual steps:
docker-compose up -d              # Start PostgreSQL + Redis
cp .env.example .env              # Copy env template (if needed)
mise exec -- pip install -r requirements.txt
./scripts/migrate.sh upgrade      # Run migrations
mise exec -- uvicorn app.main:app --reload
```

**Access Points:**
- API Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Health: http://localhost:8000/health

**Test Auth Flow:**
```bash
mise exec -- python test_auth_flow.py
```

## Developer Documentation

See [DEVELOPERS.md](DEVELOPERS.md) for:
- Database access (psql, GUI clients)
- Migration workflows and best practices
- Troubleshooting guides

## Tech Stack

- **Backend**: Python FastAPI (async/await)
- **Database**: PostgreSQL with asyncpg driver
- **Cache/Pub-Sub**: Redis
- **Storage**: S3 for media files
- **Auth**: JWT (self-managed) + Firebase Auth (future)
- **Version Management**: mise (Python 3.12, Go 1.22)

## Project Status

- ✅ **Phase 1: Foundation** (100% Complete)
  - Database schema (users, chatrooms, messages, clients)
  - JWT authentication (register, login, refresh, me)
  - Password hashing with bcrypt
  - API documentation (Swagger/ReDoc)
  - Testing infrastructure

- 🚧 **Phase 2: Core Messaging** (Next)
  - WebSocket connection management
  - Redis pub/sub integration
  - Send/receive messages
  - Message persistence

- ⏳ **Phase 3: Essential Features**
  - Group chats
  - Typing indicators
  - Read receipts
  - Message history

- ⏳ **Phase 4: Scale & Polish**
  - Media uploads (S3)
  - Push notifications
  - Load testing
  - Performance tuning

## Tech Stack Rationale

### Database Driver: asyncpg (not psycopg2)
**Why asyncpg?**
- Native async/await support - works seamlessly with FastAPI's async architecture
- 3-5x faster than psycopg2 in benchmarks ([source](https://github.com/MagicStack/asyncpg#performance))
- Non-blocking I/O critical for handling 100K-1M concurrent users
- Direct protocol implementation (no libpq dependency)

**Trade-off**: psycopg2 has wider ecosystem support, but asyncpg's performance is essential for real-time messaging at scale.
