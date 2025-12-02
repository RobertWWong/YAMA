"""Add password_hash to users

Revision ID: a1b2c3d4e5f6
Revises: 5f208307c1ad
Create Date: 2025-11-26 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


revision = 'a1b2c3d4e5f6'
down_revision = '5f208307c1ad'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add password_hash column (nullable for Firebase users)
    op.add_column('users', sa.Column('password_hash', sa.String(length=255), nullable=True))


def downgrade() -> None:
    # Remove password_hash column
    op.drop_column('users', 'password_hash')
