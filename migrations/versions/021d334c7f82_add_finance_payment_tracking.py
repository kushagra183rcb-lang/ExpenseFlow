
"""Add finance payment tracking

Revision ID: 021d334c7f82
Revises: 305cdc11b4e2
Create Date: 2026-12-02 22:46:54.191206

"""

from alembic import op
import sqlalchemy as sa


# Revision identifiers
revision = "021d334c7f82"
down_revision = "305cdc11b4e2"
branch_labels = None
depends_on = None


def upgrade():

    # Add Finance workflow columns
    op.add_column(
        "expense_reports",
        sa.Column("forwarded_to_finance_at", sa.DateTime(), nullable=True)
    )

    op.add_column(
        "expense_reports",
        sa.Column("forwarded_by_id", sa.Integer(), nullable=True)
    )

    op.add_column(
        "expense_reports",
        sa.Column("paid_by_id", sa.Integer(), nullable=True)
    )

    op.add_column(
        "expense_reports",
        sa.Column("payment_reference", sa.String(length=120), nullable=True)
    )

    op.add_column(
        "expense_reports",
        sa.Column("payment_remarks", sa.Text(), nullable=True)
    )

    # Add named foreign key constraints
    op.create_foreign_key(
        "fk_expense_reports_forwarded_by_id_users",
        "expense_reports",
        "users",
        ["forwarded_by_id"],
        ["id"]
    )

    op.create_foreign_key(
        "fk_expense_reports_paid_by_id_users",
        "expense_reports",
        "users",
        ["paid_by_id"],
        ["id"]
    )


def downgrade():

    # Remove foreign key constraints
    op.drop_constraint(
        "fk_expense_reports_paid_by_id_users",
        "expense_reports",
        type_="foreignkey"
    )

    op.drop_constraint(
        "fk_expense_reports_forwarded_by_id_users",
        "expense_reports",
        type_="foreignkey"
    )

    # Remove Finance workflow columns
    op.drop_column("expense_reports", "payment_remarks")
    op.drop_column("expense_reports", "payment_reference")
    op.drop_column("expense_reports", "paid_by_id")
    op.drop_column("expense_reports", "forwarded_by_id")
    op.drop_column("expense_reports", "forwarded_to_finance_at")
