
from datetime import datetime, timezone

from app import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash


def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="employee")
    created_at = db.Column(db.DateTime, default=utc_now)

    # Password management
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    # Relationships
    reports = db.relationship(
        "ExpenseReport",
        back_populates="owner",
        foreign_keys="ExpenseReport.owner_id"
    )

    assignments = db.relationship(
        "ReportApprover",
        back_populates="approver"
    )

    forwarded_reports = db.relationship(
        "ExpenseReport",
        back_populates="forwarded_by",
        foreign_keys="ExpenseReport.forwarded_by_id"
    )

    paid_reports = db.relationship(
        "ExpenseReport",
        back_populates="paid_by",
        foreign_keys="ExpenseReport.paid_by_id"
    )


class ExpenseReport(db.Model):
    __tablename__ = "expense_reports"

    id = db.Column(db.Integer, primary_key=True)

    owner_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    title = db.Column(db.String(200), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)

    status = db.Column(
        db.String(30),
        nullable=False,
        default="draft"
    )

    total_amount = db.Column(
        db.Numeric(12, 2),
        nullable=False,
        default=0
    )

    created_at = db.Column(db.DateTime, default=utc_now)
    updated_at = db.Column(db.DateTime, default=utc_now, onupdate=utc_now)

    submitted_at = db.Column(db.DateTime)
    approved_at = db.Column(db.DateTime)

    # Finance workflow fields
    forwarded_to_finance_at = db.Column(db.DateTime)

    forwarded_by_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id")
    )

    paid_at = db.Column(db.DateTime)

    paid_by_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id")
    )

    payment_reference = db.Column(db.String(120))
    payment_remarks = db.Column(db.Text)

    archived_at = db.Column(db.DateTime)

    # Relationships
    owner = db.relationship(
        "User",
        back_populates="reports",
        foreign_keys=[owner_id]
    )

    forwarded_by = db.relationship(
        "User",
        back_populates="forwarded_reports",
        foreign_keys=[forwarded_by_id]
    )

    paid_by = db.relationship(
        "User",
        back_populates="paid_reports",
        foreign_keys=[paid_by_id]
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
        cascade="all, delete-orphan"
    )

    comments = db.relationship(
        "ReportComment",
        back_populates="report",
        cascade="all, delete-orphan"
    )

    alerts = db.relationship(
        "ReportAlert",
        back_populates="report",
        cascade="all, delete-orphan"
    )

    def update_total(self):
        self.total_amount = sum(
            (item.amount or 0) for item in self.items
        )


class ExpenseItem(db.Model):
    __tablename__ = "expense_items"

    id = db.Column(db.Integer, primary_key=True)

    report_id = db.Column(
        db.Integer,
        db.ForeignKey("expense_reports.id"),
        nullable=False
    )

    expense_date = db.Column(db.Date, nullable=False)
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    category = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    receipt_path = db.Column(db.String(255))

    created_at = db.Column(db.DateTime, default=utc_now)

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

    assigned_at = db.Column(db.DateTime, default=utc_now)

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
        nullable=False
    )

    actor_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    old_status = db.Column(db.String(30))
    new_status = db.Column(db.String(30))
    reason = db.Column(db.Text)

    created_at = db.Column(db.DateTime, default=utc_now)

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
        nullable=False
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    comment = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=utc_now)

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
