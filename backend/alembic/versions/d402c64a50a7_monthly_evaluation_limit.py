"""Limit each resident to one new evaluation per month."""

import sqlalchemy as sa
from alembic import op

revision = "d402c64a50a7"
down_revision = "7b813f4499c1"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("community_evaluations", sa.Column("monthly_slot", sa.Integer(), nullable=True))
    # Reserve the monthly slot with the earliest submission, preserving any other legacy responses.
    op.execute(sa.text("""
        UPDATE community_evaluations SET monthly_slot = 1
        WHERE id IN (SELECT MIN(id) FROM community_evaluations GROUP BY resident_id, month)
    """))
    op.create_index(
        "ux_community_evaluation_monthly_slot", "community_evaluations",
        ["resident_id", "month", "monthly_slot"], unique=True,
    )


def downgrade():
    op.drop_index("ux_community_evaluation_monthly_slot", table_name="community_evaluations")
    with op.batch_alter_table("community_evaluations") as batch:
        batch.drop_column("monthly_slot")
