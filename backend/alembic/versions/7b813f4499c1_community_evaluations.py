"""Add monthly community evaluations."""

import sqlalchemy as sa
from alembic import op

from app.db.base import UTCDateTime

revision = "7b813f4499c1"
down_revision = "e805774f7838"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "community_evaluations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("resident_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("community_id", sa.Integer(), sa.ForeignKey("communities.id"), nullable=False),
        sa.Column("month", sa.String(7), nullable=False),
        sa.Column("questionnaire_version", sa.Integer(), nullable=False),
        sa.Column("ratings", sa.JSON(), nullable=False),
        sa.Column("suggestion", sa.String(500), nullable=False),
        sa.Column("created_at", UTCDateTime(), nullable=False),
        sa.UniqueConstraint("resident_id", "community_id", "month", name="uq_community_evaluation_month"),
    )


def downgrade():
    op.drop_table("community_evaluations")
