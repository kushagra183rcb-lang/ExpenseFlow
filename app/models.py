
from datetime import datetime, timezone
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from app import db


def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="employee")
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)

    reports = db.relationship(
        "ExpenseReport",
        back_populates="owner",
        foreign_keys="ExpenseReport.owner_id"
    )

    assignments = db.relationship(
        "ReportApprover",
        back_populates="approver",
        foreign_keys="ReportApprover.approver_id"
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class ExpenseReport(db.Model):
    __tablename__ = "expense_reports"

    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    title = db.Column(db.String(200), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)

    status = db.Column(db.String(20), nullable=False, default="draft", index=True)

    # This value will only be calculated and updated by the server.
    total_amount = db.Column(db.Numeric(12, 2), nullable=False, default=0)

    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)
    updated_at = db.Column(db.DateTime, default=utc_now, onupdate=utc_now)

    submitted_at = db.Column(db.DateTime)
    approved_at = db.Column(db.DateTime)
    paid_at = db.Column(db.DateTime)
    archived_at = db.Column(db.DateTime)

    owner = db.relationship(
        "User",
        back_populates="reports",
        foreign_keys=[owner_id]
    )

    items = db.relationship(
        "ExpenseItem",
        back_populates="report",
        cascade="all, delete-orphan"
    )

    approver_assignments = db.relationship(
        "ReportApprover",
        back_populates="report",
        cascade="all, delete-orphan"
    )

    history = db.relationship(
        "ReportHistory",
        back_populates="report",
        order_by="ReportHistory.created_at",
        cascade="all, delete-orphan"
    )

    comments = db.relationship(
        "ReportComment",
        back_populates="report",
        order_by="ReportComment.created_at",
        cascade="all, delete-orphan"
    )

    alerts = db.relationship(
        "ReportAlert",
        back_populates="report",
        cascade="all, delete-orphan"
    )

    def calculate_total(self):
        """Calculate the report total from its expense items."""
        from decimal import Decimal

        return sum(
            (item.amount for item in self.items),
            Decimal("0.00")
        )

    def update_total(self):
        """Server-side total update."""
        self.total_amount = self.calculate_total()


class ExpenseItem(db.Model):
    __tablename__ = "expense_items"

    id = db.Column(db.Integer, primary_key=True)

    report_id = db.Column(
        db.Integer,
        db.ForeignKey("expense_reports.id"),
        nullable=False,
        index=True
    )

    expense_date = db.Column(db.Date, nullable=False)
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    description = db.Column(db.String(500), nullable=False)
    receipt_path = db.Column(db.String(500))

    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)

    report = db.relationship(
        "ExpenseReport",
        back_populates="items"
    )


class ReportApprover(db.Model):
    __tablename__ = "report_approvers"

    id = db.Column(db.Integer, primary_key=True)

    report_id = db.Column(
        db.Integer,
        db.ForeignKey("expense_reports.id"),
        nullable=False
    )

    approver_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    assigned_at = db.Column(db.DateTime, default=utc_now, nullable=False)

    report = db.relationship(
        "ExpenseReport",
        back_populates="approver_assignments"
    )

    approver = db.relationship(
        "User",
        back_populates="assignments"
    )

    __table_args__ = (
        db.UniqueConstraint(
            "report_id",
            "approver_id",
            name="unique_report_approver"
        ),
    )


class ReportHistory(db.Model):
    __tablename__ = "report_history"

    id = db.Column(db.Integer, primary_key=True)

    report_id = db.Column(
        db.Integer,
        db.ForeignKey("expense_reports.id"),
        nullable=False,
        index=True
    )

    actor_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    old_status = db.Column(db.String(20))
    new_status = db.Column(db.String(20), nullable=False)
    reason = db.Column(db.Text)

    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)

    report = db.relationship(
        "ExpenseReport",
        back_populates="history"
    )

    actor = db.relationship("User")


class ReportComment(db.Model):
    __tablename__ = "report_comments"

    id = db.Column(db.Integer, primary_key=True)

    report_id = db.Column(
        db.Integer,
        db.ForeignKey("expense_reports.id"),
        nullable=False,
        index=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    comment = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)

    report = db.relationship(
        "ExpenseReport",
        back_populates="comments"
    )

    user = db.relationship("User")


class ReportAlert(db.Model):
    __tablename__ = "report_alerts"

    id = db.Column(db.Integer, primary_key=True)

    report_id = db.Column(
        db.Integer,
        db.ForeignKey("expense_reports.id"),
        nullable=False
    )

    approver_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    dismissed_at = db.Column(db.DateTime)
    reappears_at = db.Column(db.DateTime)

    report = db.relationship(
        "ExpenseReport",
        back_populates="alerts"
    )

    approver = db.relationship("User")

    __table_args__ = (
        db.UniqueConstraint(
            "report_id",
            "approver_id",
            name="unique_report_alert"
        ),
    )
