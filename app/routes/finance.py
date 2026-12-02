
from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    flash,
    request,
    abort
)

from flask_login import login_required, current_user

from app import db
from app.models import (
    ExpenseReport,
    ReportHistory,
    utc_now
)


finance = Blueprint("finance", __name__)


# --------------------------------------------------
# FINANCE ROLE CHECK
# --------------------------------------------------

def require_finance():

    if current_user.role != "finance":
        abort(403)


# --------------------------------------------------
# FINANCE DASHBOARD
# --------------------------------------------------

@finance.route("/finance/dashboard")
@login_required
def dashboard():

    require_finance()

    forwarded_reports = ExpenseReport.query.filter_by(
        status="forwarded_to_finance",
        archived_at=None
    ).order_by(
        ExpenseReport.forwarded_to_finance_at.asc()
    ).all()

    paid_reports = ExpenseReport.query.filter_by(
        status="paid",
        archived_at=None
    ).order_by(
        ExpenseReport.paid_at.desc()
    ).limit(10).all()

    return render_template(
        "finance/dashboard.html",
        forwarded_reports=forwarded_reports,
        paid_reports=paid_reports
    )


# --------------------------------------------------
# MARK REPORT AS PAID
# --------------------------------------------------

@finance.route(
    "/finance/reports/<int:report_id>/mark-paid",
    methods=["POST"]
)
@login_required
def mark_paid(report_id):

    require_finance()

    report = ExpenseReport.query.filter_by(
        id=report_id,
        status="forwarded_to_finance",
        archived_at=None
    ).first_or_404()

    transaction_reference = request.form.get(
        "payment_reference",
        ""
    ).strip()

    payment_remarks = request.form.get(
        "payment_remarks",
        ""
    ).strip()

    # Transaction reference is mandatory.
    if not transaction_reference:

        flash(
            "Transaction reference is required to mark a report as paid.",
            "danger"
        )

        return redirect(url_for("finance.dashboard"))

    if len(transaction_reference) > 120:

        flash(
            "Transaction reference cannot exceed 120 characters.",
            "danger"
        )

        return redirect(url_for("finance.dashboard"))

    try:

        old_status = report.status

        report.status = "paid"
        report.paid_at = utc_now()
        report.paid_by_id = current_user.id
        report.payment_reference = transaction_reference
        report.payment_remarks = payment_remarks or None

        history_entry = ReportHistory(
            report_id=report.id,
            actor_id=current_user.id,
            old_status=old_status,
            new_status="paid",
            reason=(
                f"Payment completed. "
                f"Transaction reference: {transaction_reference}"
            )
        )

        db.session.add(history_entry)
        db.session.commit()

        flash(
            f"Report #{report.id} has been marked as paid successfully.",
            "success"
        )

    except Exception:

        db.session.rollback()

        flash(
            "Payment confirmation failed. Please try again.",
            "danger"
        )

    return redirect(url_for("finance.dashboard"))
