
from decimal import Decimal

from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    flash
)
from flask_login import login_required, current_user
from sqlalchemy import func

from app import db
from app.models import ExpenseReport
from app.routes.forms import ExpenseReportForm


employee = Blueprint("employee", __name__, url_prefix="/employee")


# --------------------------------------------------
# EMPLOYEE DASHBOARD
# --------------------------------------------------

@employee.route("/dashboard")
@login_required
def dashboard():

    reports = ExpenseReport.query.filter_by(
        owner_id=current_user.id,
        archived_at=None
    )

    total_reports = reports.count()
    draft_reports = reports.filter_by(status="draft").count()
    pending_reports = reports.filter_by(status="submitted").count()
    approved_reports = reports.filter_by(status="approved").count()
    paid_reports = reports.filter_by(status="paid").count()

    reimbursement_due = db.session.query(
        func.coalesce(func.sum(ExpenseReport.total_amount), 0)
    ).filter(
        ExpenseReport.owner_id == current_user.id,
        ExpenseReport.status == "approved",
        ExpenseReport.archived_at.is_(None)
    ).scalar()

    paid_total = db.session.query(
        func.coalesce(func.sum(ExpenseReport.total_amount), 0)
    ).filter(
        ExpenseReport.owner_id == current_user.id,
        ExpenseReport.status == "paid",
        ExpenseReport.archived_at.is_(None)
    ).scalar()

    recent_reports = reports.order_by(
        ExpenseReport.created_at.desc()
    ).limit(5).all()

    return render_template(
        "employee/dashboard.html",
        total_reports=total_reports,
        draft_reports=draft_reports,
        pending_reports=pending_reports,
        approved_reports=approved_reports,
        paid_reports=paid_reports,
        reimbursement_due=reimbursement_due,
        paid_total=paid_total,
        recent_reports=recent_reports
    )


# --------------------------------------------------
# CREATE EXPENSE REPORT
# --------------------------------------------------

@employee.route("/reports/new", methods=["GET", "POST"])
@login_required
def create_report():

    form = ExpenseReportForm()

    if form.validate_on_submit():

        title = form.title.data.strip()
        start_date = form.start_date.data
        end_date = form.end_date.data

        if end_date < start_date:
            flash(
                "End date cannot be earlier than start date.",
                "danger"
            )
            return render_template(
                "employee/create_report.html",
                form=form
            )

        report = ExpenseReport(
            owner_id=current_user.id,
            title=title,
            start_date=start_date,
            end_date=end_date,
            status="draft",
            total_amount=Decimal("0.00")
        )

        try:
            db.session.add(report)
            db.session.commit()

            flash(
                "Expense report created successfully!",
                "success"
            )

            return redirect(
                url_for(
                    "employee.report_details",
                    report_id=report.id
                )
            )

        except Exception:
            db.session.rollback()

            flash(
                "Could not create the expense report. Please try again.",
                "danger"
            )

    return render_template(
        "employee/create_report.html",
        form=form
    )


# --------------------------------------------------
# EXPENSE REPORT DETAILS
# --------------------------------------------------

@employee.route("/reports/<int:report_id>")
@login_required
def report_details(report_id):

    report = ExpenseReport.query.filter_by(
        id=report_id,
        owner_id=current_user.id,
        archived_at=None
    ).first_or_404()

    return render_template(
        "employee/report_details.html",
        report=report
    )
