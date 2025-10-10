"""add_person_document_table

Revision ID: c7e8a9f2d5b3
Revises: 1b76c1108743
Create Date: 2025-10-10 16:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c7e8a9f2d5b3'
down_revision: Union[str, Sequence[str], None] = '1b76c1108743'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add person_document table for SharePoint imported documents."""
    op.create_table(
        'person_document',
        sa.Column('person_id', sa.UUID(), nullable=False),
        sa.Column('file_name', sa.Text(), nullable=False),
        sa.Column('storage_path', sa.Text(), nullable=False),
        sa.Column('mime_type', sa.Text(), nullable=True),
        sa.Column('size_bytes', sa.Integer(), nullable=True),
        sa.Column('sharepoint_url', sa.Text(), nullable=True),
        sa.Column('imported_by_user_id', sa.UUID(), nullable=False),
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['person_id'], ['person.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['imported_by_user_id'], ['user_account.id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_person_document_person', 'person_document', ['person_id'], unique=False)


def downgrade() -> None:
    """Remove person_document table."""
    op.drop_index('idx_person_document_person', table_name='person_document')
    op.drop_table('person_document')

