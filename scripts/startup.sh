#!/bin/bash
# YAMA Quick Start Script
# Starts databases, sets up environment, runs migrations, and launches FastAPI server

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_ROOT"

echo "🚀 Starting YAMA..."

# Check if .env exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file..."
    cp .env.example .env
    
    # Generate SECRET_KEY if openssl is available
    if command -v openssl &> /dev/null; then
        SECRET_KEY=$(openssl rand -hex 32)
        sed -i "s/your-secret-key-here-generate-with-openssl-rand-hex-32/$SECRET_KEY/" .env
        echo "✅ Generated SECRET_KEY"
    else
        echo "⚠️  Please manually set SECRET_KEY in .env"
    fi
fi

# Start Docker containers
echo "🐳 Starting PostgreSQL and Redis..."
docker-compose up -d

# Wait for PostgreSQL to be ready
echo "⏳ Waiting for PostgreSQL..."
sleep 3

# Install dependencies with mise
echo "📦 Installing dependencies..."
mise exec -- pip install -q -r requirements.txt

# Run migrations
echo "🗄️  Running database migrations..."
./scripts/migrate.sh upgrade

# Start FastAPI server
echo "✨ Starting FastAPI server..."
echo ""
echo "Server running at: http://0.0.0.0:8000"
echo "API Documentation: http://0.0.0.0:8000/docs"
echo "ReDoc: http://0.0.0.0:8000/redoc"
echo "Health check: http://0.0.0.0:8000/health"
echo "Chatroom test: http://0.0.0.0:8000/chatroom"
echo ""
echo "Auth Endpoints:"
echo "  POST /api/v1/auth/register"
echo "  POST /api/v1/auth/login"
echo "  POST /api/v1/auth/refresh"
echo "  GET  /api/v1/auth/me"
echo ""
echo "Press Ctrl+C to stop"
echo ""

mise exec -- uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
