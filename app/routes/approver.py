
from flask import (
    Blueprint,
    render_template,
    abort,
    redirect,
    url_for,
    flash,
    request
)
from flask_login import login_required, current_user

from app import db
from app.models import (
    ExpenseReport,
    ReportApprover,
    ReportHistory,
    utc_now
)
from app.routes.forms import RejectReportForm


approver = Blueprint(
    "approver",
    __name__,
    url_prefix="/approver"
)


# --------------------------------------------------
# CHECK APPROVER ACCESS
# --------------------------------------------------

def require_approver():

    if current_user.role != "approver":
        abort(403)


# --------------------------------------------------
# GET A REPORT ASSIGNED TO THE CURRENT APPROVER
# --------------------------------------------------

def get_assigned_report(report_id):

    assignment = ReportApprover.query.filter_by(
        report_id=report_id,
        approver_id=current_user.id
    ).first()

    if not assignment:
        abort(403)

    report = ExpenseReport.query.filter_by(
        id=report_id,
        status="submitted",
        archived_at=None
    ).first_or_404()

    if report.owner_id == current_user.id:
        abort(403)

    return report


# --------------------------------------------------
# APPROVER DASHBOARD
# --------------------------------------------------

@approver.route("/dashboard")
@login_required
def dashboard():

    require_approver()

    # Base query: only submitted reports assigned
    # to the currently logged-in approver.
    pending_reports = (
        ExpenseReport.query
        .join(
            ReportApprover,
            ReportApprover.report_id == ExpenseReport.id
        )
        .filter(
            ReportApprover.approver_id == current_user.id,
            ExpenseReport.status == "submitted",
            ExpenseReport.archived_at.is_(None),
            ExpenseReport.owner_id != current_user.id
        )
    )

    # --------------------------------------------------
    # SEARCH
    # --------------------------------------------------

    search_query = request.args.get("q", "").strip()

    if search_query:
        pending_reports = pending_reports.filter(
            ExpenseReport.title.ilike(f"%{search_query}%")
        )

    # --------------------------------------------------
    # STATUS FILTER
    # --------------------------------------------------

    # The current approver queue contains only submitted
    # reports. Keep this restriction for workflow security.
    selected_status = request.args.get("status", "submitted")

    if selected_status != "submitted":
        selected_status = "submitted"

    # --------------------------------------------------
    # SORTING
    # --------------------------------------------------

    selected_sort = request.args.get("sort", "newest")

    allowed_sorts = [
        "newest",
        "oldest",
        "amount_high",
        "amount_low"
    ]

    if selected_sort not in allowed_sorts:
        selected_sort = "newest"

    if selected_sort == "newest":

        pending_reports = pending_reports.order_by(
            ExpenseReport.submitted_at.desc(),
            ExpenseReport.id.desc()
        )

    elif selected_sort == "oldest":

        pending_reports = pending_reports.order_by(
            ExpenseReport.submitted_at.asc(),
            ExpenseReport.id.asc()
        )

    elif selected_sort == "amount_high":

        pending_reports = pending_reports.order_by(
            ExpenseReport.total_amount.desc(),
            ExpenseReport.id.desc()
        )

    elif selected_sort == "amount_low":

        pending_reports = pending_reports.order_by(
            ExpenseReport.total_amount.asc(),
            ExpenseReport.id.asc()
        )

    # --------------------------------------------------
    # PAGE SIZE
    # --------------------------------------------------

    try:
        per_page = int(request.args.get("per_page", 5))
    except (TypeError, ValueError):
        per_page = 5

    if per_page not in [5, 10]:
        per_page = 5

    # --------------------------------------------------
    # PAGE NUMBER
    # --------------------------------------------------

    try:
        page = int(request.args.get("page", 1))
    except (TypeError, ValueError):
        page = 1

    if page < 1:
        page = 1

    # --------------------------------------------------
    # PAGINATION
    # --------------------------------------------------

    reports_pagination = pending_reports.paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )

    pending_reports = reports_pagination.items

    return render_template(
        "approver/dashboard.html",
        pending_reports=pending_reports,
        reports_pagination=reports_pagination,
        search_query=search_query,
        selected_status=selected_status,
        selected_sort=selected_sort,
        per_page=per_page
    )


# --------------------------------------------------
# REVIEW EXPENSE REPORT
# --------------------------------------------------

@approver.route("/reports/<int:report_id>")
@login_required
def review_report(report_id):

    require_approver()

    report = get_assigned_report(report_id)

    reject_form = RejectReportForm()

    return render_template(
        "approver/review_report.html",
        report=report,
        reject_form=reject_form
    )


# --------------------------------------------------
# APPROVE EXPENSE REPORT
# --------------------------------------------------

@approver.route(
    "/reports/<int:report_id>/approve",
    methods=["POST"]
)
@login_required
def approve_report(report_id):

    require_approver()

    report = get_assigned_report(report_id)

    try:
        old_status = report.status

        report.status = "approved"
        report.approved_at = utc_now()

        history_entry = ReportHistory(
            report_id=report.id,
            actor_id=current_user.id,
            old_status=old_status,
            new_status="approved",
            reason=None
        )

        db.session.add(history_entry)
        db.session.commit()

        flash(
            f"Report #{report.id} has been approved successfully.",
            "success"
        )

    except Exception:
        db.session.rollback()

        flash(
            "Could not approve this report. Please try again.",
            "danger"
        )

    return redirect(url_for("approver.dashboard"))


# --------------------------------------------------
# REJECT EXPENSE REPORT
# --------------------------------------------------

@approver.route(
    "/reports/<int:report_id>/reject",
    methods=["POST"]
)
@login_required
def reject_report(report_id):

    require_approver()

    report = get_assigned_report(report_id)

    form = RejectReportForm()

    if form.validate_on_submit():

        reason = form.reason.data.strip()

        if len(reason) < 5:
            flash(
                "Please provide a meaningful rejection reason.",
                "danger"
            )

            return redirect(
                url_for(
                    "approver.review_report",
                    report_id=report.id
                )
            )

        try:
            old_status = report.status

            report.status = "draft"
            report.submitted_at = None
            report.approved_at = None

            history_entry = ReportHistory(
                report_id=report.id,
                actor_id=current_user.id,
                old_status=old_status,
                new_status="draft",
                reason=reason
            )

            db.session.add(history_entry)
            db.session.commit()

            flash(
                f"Report #{report.id} has been rejected and returned to Draft. The employee can now make changes.",
                "success"
            )

        except Exception:
            db.session.rollback()

            flash(
                "Could not reject this report. Please try again.",
                "danger"
            )

    else:
        for field_errors in form.errors.values():
            for error in field_errors:
                flash(error, "danger")

        return redirect(
            url_for(
                "approver.review_report",
                report_id=report.id
            )
        )

    return redirect(url_for("approver.dashboard"))
