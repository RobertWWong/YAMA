#!/bin/bash
# Database migration helper script

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
ALEMBIC="$PROJECT_ROOT/.venv/bin/alembic"

cd "$PROJECT_ROOT"

case "$1" in
    generate)
        if [ -z "$2" ]; then
            echo "Usage: $0 generate <migration_message>"
            exit 1
        fi
        echo "Generating migration: $2"
        $ALEMBIC revision --autogenerate -m "$2"
        ;;
    upgrade)
        echo "Applying migrations..."
        $ALEMBIC upgrade head
        ;;
    downgrade)
        echo "Rolling back one migration..."
        $ALEMBIC downgrade -1
        ;;
    history)
        $ALEMBIC history
        ;;
    current)
        $ALEMBIC current
        ;;
    *)
        echo "Usage: $0 {generate|upgrade|downgrade|history|current}"
        echo ""
        echo "Commands:"
        echo "  generate <msg>  - Generate new migration"
        echo "  upgrade         - Apply all pending migrations"
        echo "  downgrade       - Rollback one migration"
        echo "  history         - Show migration history"
        echo "  current         - Show current migration version"
        exit 1
        ;;
esac
