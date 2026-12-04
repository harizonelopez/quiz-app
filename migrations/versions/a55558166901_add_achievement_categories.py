
"""Add achievement categories

Revision ID: a55558166901
Revises: 9e46e844c5e0
Create Date: 2026-12-04 14:05:03.285463
"""

from alembic import op
import sqlalchemy as sa


revision = 'a55558166901'
down_revision = '9e46e844c5e0'
branch_labels = None
depends_on = None


def upgrade():
    # Add the category column temporarily as nullable
    with op.batch_alter_table('achievements') as batch_op:
        batch_op.add_column(
            sa.Column(
                'category',
                sa.String(length=50),
                nullable=True
            )
        )

    # Give existing achievements a default category
    op.execute(
        "UPDATE achievements "
        "SET category = 'milestones' "
        "WHERE category IS NULL"
    )

    # Make category mandatory
    with op.batch_alter_table('achievements') as batch_op:
        batch_op.alter_column(
            'category',
            existing_type=sa.String(length=50),
            nullable=False
        )


def downgrade():
    with op.batch_alter_table('achievements') as batch_op:
        batch_op.drop_column('category')
