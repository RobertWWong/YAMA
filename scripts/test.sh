#!/bin/bash
# YAMA Test Runner
# Runs different test groups with proper environment setup

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_ROOT"

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Parse arguments
TEST_GROUP="${1:-all}"
SKIP_SETUP="${2:-false}"

show_usage() {
    echo "Usage: ./scripts/test.sh [test_group] [skip_setup]"
    echo ""
    echo "Test Groups:"
    echo "  all          - Run all tests (default)"
    echo "  unit         - Run unit tests (pytest)"
    echo "  auth         - Run auth tests only (pytest tests/test_auth/)"
    echo "  e2e          - Run end-to-end tests (test_auth_flow.py)"
    echo "  integration  - Run integration tests (future)"
    echo ""
    echo "Options:"
    echo "  skip_setup   - Skip environment setup (use: ./scripts/test.sh all skip_setup)"
    echo ""
    echo "Examples:"
    echo "  ./scripts/test.sh              # Run all tests"
    echo "  ./scripts/test.sh unit         # Run unit tests only"
    echo "  ./scripts/test.sh auth         # Run auth unit tests"
    echo "  ./scripts/test.sh e2e          # Run e2e auth flow test"
    echo "  ./scripts/test.sh all skip_setup  # Skip setup, run all tests"
}

if [ "$TEST_GROUP" = "help" ] || [ "$TEST_GROUP" = "-h" ] || [ "$TEST_GROUP" = "--help" ]; then
    show_usage
    exit 0
fi

# Setup environment (unless skipped)
if [ "$SKIP_SETUP" != "skip_setup" ]; then
    echo -e "${YELLOW}🔧 Setting up test environment...${NC}"
    
    # Check if .env exists
    if [ ! -f .env ]; then
        echo -e "${YELLOW}📝 Creating .env file...${NC}"
        cp .env.example .env
        
        if command -v openssl &> /dev/null; then
            SECRET_KEY=$(openssl rand -hex 32)
            sed -i "s/your-secret-key-here-generate-with-openssl-rand-hex-32/$SECRET_KEY/" .env
            echo -e "${GREEN}✅ Generated SECRET_KEY${NC}"
        fi
    fi
    
    # Start Docker containers
    echo -e "${YELLOW}🐳 Starting PostgreSQL and Redis...${NC}"
    docker-compose up -d > /dev/null 2>&1
    
    # Wait for PostgreSQL
    echo -e "${YELLOW}⏳ Waiting for PostgreSQL...${NC}"
    sleep 3
    
    # Install dependencies
    echo -e "${YELLOW}📦 Installing dependencies...${NC}"
    mise exec -- pip install -q -r requirements.txt
    
    # Run migrations
    echo -e "${YELLOW}🗄️  Running database migrations...${NC}"
    ./scripts/migrate.sh upgrade > /dev/null 2>&1
    
    echo -e "${GREEN}✅ Environment ready${NC}\n"
else
    echo -e "${YELLOW}⏭️  Skipping environment setup${NC}\n"
fi

# Run tests based on group
case "$TEST_GROUP" in
    all)
        echo -e "${GREEN}🧪 Running all tests...${NC}\n"
        
        echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
        echo -e "${YELLOW}Unit Tests (pytest)${NC}"
        echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
        mise exec -- pytest -v
        
        echo -e "\n${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
        echo -e "${YELLOW}End-to-End Tests (requires server running)${NC}"
        echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
        echo -e "${RED}⚠️  Start server in another terminal:${NC}"
        echo -e "${RED}   mise exec -- uvicorn app.main:app --reload${NC}\n"
        read -p "Press Enter when server is running (or Ctrl+C to skip)..."
        mise exec -- python test_auth_flow.py
        ;;
        
    unit)
        echo -e "${GREEN}🧪 Running unit tests (pytest)...${NC}\n"
        mise exec -- pytest -v
        ;;
        
    auth)
        echo -e "${GREEN}🧪 Running auth unit tests...${NC}\n"
        mise exec -- pytest tests/test_auth/ -v
        ;;
        
    e2e)
        echo -e "${GREEN}🧪 Running end-to-end auth flow test...${NC}\n"
        echo -e "${RED}⚠️  Make sure server is running in another terminal:${NC}"
        echo -e "${RED}   mise exec -- uvicorn app.main:app --reload${NC}\n"
        read -p "Press Enter when server is running (or Ctrl+C to cancel)..."
        mise exec -- python test_auth_flow.py
        ;;
        
    integration)
        echo -e "${YELLOW}⏳ Integration tests not yet implemented${NC}"
        exit 0
        ;;
        
    *)
        echo -e "${RED}❌ Unknown test group: $TEST_GROUP${NC}\n"
        show_usage
        exit 1
        ;;
esac

echo -e "\n${GREEN}✅ Tests complete!${NC}"
