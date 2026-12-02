
import csv
import io
from datetime import timedelta

from flask import (
    Blueprint,
    render_template,
    abort,
    redirect,
    url_for,
    flash,
    request,
    make_response
)

from flask_login import login_required, current_user
from sqlalchemy import or_

from app import db
from app.models import (
    ExpenseReport,
    ReportApprover,
    ReportHistory,
    ReportAlert,
    utc_now
)

from app.routes.forms import RejectReportForm


approver = Blueprint(
    "approver",
    __name__,
    url_prefix="/approver"
)


# --------------------------------------------------
# STALE ALERT SETTINGS
# --------------------------------------------------

STALE_REPORT_DAYS = 3
ALERT_REAPPEAR_HOURS = 24


# --------------------------------------------------
# CHECK APPROVER ACCESS
# --------------------------------------------------

def require_approver():

    if current_user.role != "approver":
        abort(403)


# --------------------------------------------------
# SYNCHRONIZE STALE REPORT ALERTS
# --------------------------------------------------

def synchronize_stale_alerts():

    now = utc_now()

    stale_cutoff = now - timedelta(
        days=STALE_REPORT_DAYS
    )

    stale_reports = (
        ExpenseReport.query
        .join(
            ReportApprover,
            ReportApprover.report_id == ExpenseReport.id
        )
        .filter(
            ReportApprover.approver_id == current_user.id,
            ExpenseReport.status == "submitted",
            ExpenseReport.archived_at.is_(None),
            ExpenseReport.owner_id != current_user.id,
            ExpenseReport.submitted_at.isnot(None),
            ExpenseReport.submitted_at <= stale_cutoff
        )
        .all()
    )

    stale_report_ids = {
        report.id for report in stale_reports
    }

    changed = False

    for report in stale_reports:

        alert = ReportAlert.query.filter_by(
            report_id=report.id,
            approver_id=current_user.id
        ).first()

        if alert is None:

            alert = ReportAlert(
                report_id=report.id,
                approver_id=current_user.id
            )

            db.session.add(alert)

            changed = True

    existing_alerts = ReportAlert.query.filter_by(
        approver_id=current_user.id
    ).all()

    for alert in existing_alerts:

        if alert.report_id not in stale_report_ids:

            db.session.delete(alert)

            changed = True

    if changed:
        db.session.commit()

    visible_alerts = (
        ReportAlert.query
        .join(
            ExpenseReport,
            ExpenseReport.id == ReportAlert.report_id
        )
        .filter(
            ReportAlert.approver_id == current_user.id,
            ExpenseReport.status == "submitted",
            ExpenseReport.archived_at.is_(None),
            ExpenseReport.owner_id != current_user.id,
            ExpenseReport.submitted_at.isnot(None),
            ExpenseReport.submitted_at <= stale_cutoff,
            or_(
                ReportAlert.dismissed_at.is_(None),
                ReportAlert.reappears_at <= now
            )
        )
        .order_by(
            ExpenseReport.submitted_at.asc()
        )
        .all()
    )

    return visible_alerts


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

    stale_alerts = synchronize_stale_alerts()

    # Pending reports awaiting approval.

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

    # Approved reports awaiting Finance forwarding.

    approved_reports = (
        ExpenseReport.query
        .join(
            ReportApprover,
            ReportApprover.report_id == ExpenseReport.id
        )
        .filter(
            ReportApprover.approver_id == current_user.id,
            ExpenseReport.status == "approved",
            ExpenseReport.archived_at.is_(None),
            ExpenseReport.owner_id != current_user.id
        )
        .order_by(
            ExpenseReport.approved_at.desc(),
            ExpenseReport.id.desc()
        )
        .all()
    )

    # Search.

    search_query = request.args.get(
        "q", ""
    ).strip()

    if search_query:

        pending_reports = pending_reports.filter(
            ExpenseReport.title.ilike(
                f"%{search_query}%"
            )
        )

    # Status restriction.

    selected_status = request.args.get(
        "status", "submitted"
    )

    if selected_status != "submitted":
        selected_status = "submitted"

    # Sorting.

    selected_sort = request.args.get(
        "sort", "newest"
    )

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

    # Page size.

    try:

        per_page = int(
            request.args.get("per_page", 5)
        )

    except (TypeError, ValueError):

        per_page = 5

    if per_page not in [5, 10]:
        per_page = 5

    # Page number.

    try:

        page = int(
            request.args.get("page", 1)
        )

    except (TypeError, ValueError):

        page = 1

    if page < 1:
        page = 1

    # Pagination.

    reports_pagination = pending_reports.paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )

    pending_reports = reports_pagination.items

    return render_template(
        "approver/dashboard.html",
        pending_reports=pending_reports,
        approved_reports=approved_reports,
        reports_pagination=reports_pagination,
        search_query=search_query,
        selected_status=selected_status,
        selected_sort=selected_sort,
        per_page=per_page,
        stale_alerts=stale_alerts
    )


# --------------------------------------------------
# DISMISS STALE REPORT ALERT
# --------------------------------------------------

@approver.route(
    "/alerts/<int:alert_id>/dismiss",
    methods=["POST"]
)
@login_required
def dismiss_stale_alert(alert_id):

    require_approver()

    alert = ReportAlert.query.filter_by(
        id=alert_id,
        approver_id=current_user.id
    ).first_or_404()

    report = alert.report

    now = utc_now()

    stale_cutoff = now - timedelta(
        days=STALE_REPORT_DAYS
    )

    if (
        report.status != "submitted"
        or report.archived_at is not None
        or report.submitted_at is None
        or report.submitted_at > stale_cutoff
        or report.owner_id == current_user.id
    ):

        db.session.delete(alert)
        db.session.commit()

        flash(
            "This stale alert is no longer applicable.",
            "info"
        )

        return redirect(
            url_for("approver.dashboard")
        )

    alert.dismissed_at = now

    alert.reappears_at = now + timedelta(
        hours=ALERT_REAPPEAR_HOURS
    )

    db.session.commit()

    flash(
        "Alert dismissed. It will reappear after 24 hours if the report is still pending.",
        "success"
    )

    return redirect(
        url_for("approver.dashboard")
    )


# --------------------------------------------------
# EXPORT APPROVED BUT UNPAID REPORTS TO CSV
# --------------------------------------------------

@approver.route("/reports/export-csv")
@login_required
def export_approved_reports_csv():

    require_approver()

    reports = (
        ExpenseReport.query
        .join(
            ReportApprover,
            ReportApprover.report_id == ExpenseReport.id
        )
        .filter(
            ReportApprover.approver_id == current_user.id,
            ExpenseReport.status == "approved",
            ExpenseReport.archived_at.is_(None),
            ExpenseReport.owner_id != current_user.id
        )
        .order_by(
            ExpenseReport.approved_at.desc()
        )
        .all()
    )

    output = io.StringIO(newline="")

    writer = csv.writer(output)

    writer.writerow([
        "Report ID",
        "Report Title",
        "Employee Name",
        "Total Amount",
        "Submission Date",
        "Approval Date"
    ])

    for report in reports:

        submission_date = (
            report.submitted_at.strftime(
                "%Y-%m-%d %H:%M:%S"
            )
            if report.submitted_at
            else ""
        )

        approval_date = (
            report.approved_at.strftime(
                "%Y-%m-%d %H:%M:%S"
            )
            if report.approved_at
            else ""
        )

        writer.writerow([
            report.id,
            report.title,
            report.owner.name,
            report.total_amount,
            submission_date,
            approval_date
        ])

    response = make_response(
        "\ufeff" + output.getvalue()
    )

    response.headers["Content-Type"] = (
        "text/csv; charset=utf-8"
    )

    response.headers["Content-Disposition"] = (
        "attachment; filename=approved_unpaid_reports.csv"
    )

    return response


# --------------------------------------------------
# BULK APPROVE / REJECT EXPENSE REPORTS
# --------------------------------------------------

@approver.route(
    "/reports/bulk-action",
    methods=["POST"]
)
@login_required
def bulk_action():

    require_approver()

    action = request.form.get(
        "action", ""
    ).strip()

    selected_ids = request.form.getlist(
        "report_ids"
    )

    if action not in ["approve", "reject"]:

        flash(
            "Invalid bulk action.",
            "danger"
        )

        return redirect(
            url_for("approver.dashboard")
        )

    if not selected_ids:

        flash(
            "Please select at least one expense report.",
            "warning"
        )

        return redirect(
            url_for("approver.dashboard")
        )

    reason = request.form.get(
        "reason", ""
    ).strip()

    if action == "reject" and len(reason) < 5:

        flash(
            "Please provide a rejection reason of at least 5 characters.",
            "danger"
        )

        return redirect(
            url_for("approver.dashboard")
        )

    try:

        report_ids = list(
            dict.fromkeys(
                int(report_id)
                for report_id in selected_ids
            )
        )

    except (TypeError, ValueError):

        flash(
            "Invalid report selection.",
            "danger"
        )

        return redirect(
            url_for("approver.dashboard")
        )

    successful = 0
    skipped = 0

    try:

        for report_id in report_ids:

            assignment = ReportApprover.query.filter_by(
                report_id=report_id,
                approver_id=current_user.id
            ).first()

            if not assignment:

                skipped += 1
                continue

            report = ExpenseReport.query.filter_by(
                id=report_id,
                status="submitted",
                archived_at=None
            ).first()

            if (
                not report
                or report.owner_id == current_user.id
            ):

                skipped += 1
                continue

            old_status = report.status

            if action == "approve":

                report.status = "approved"
                report.approved_at = utc_now()

                history_reason = None

            else:

                report.status = "draft"
                report.submitted_at = None
                report.approved_at = None

                history_reason = reason

            history_entry = ReportHistory(
                report_id=report.id,
                actor_id=current_user.id,
                old_status=old_status,
                new_status=report.status,
                reason=history_reason
            )

            db.session.add(history_entry)

            successful += 1

        db.session.commit()

        if successful > 0:

            action_label = (
                "approved"
                if action == "approve"
                else "rejected"
            )

            flash(
                f"{successful} report(s) {action_label} successfully.",
                "success"
            )

        if skipped > 0:

            flash(
                f"{skipped} report(s) were skipped because they were no longer eligible or were not assigned to you.",
                "warning"
            )

        if successful == 0 and skipped == 0:

            flash(
                "No reports were processed.",
                "warning"
            )

    except Exception:

        db.session.rollback()

        flash(
            "A problem occurred while processing the selected reports. No bulk changes were saved.",
            "danger"
        )

    return redirect(
        url_for("approver.dashboard")
    )


# --------------------------------------------------
# REVIEW EXPENSE REPORT
# --------------------------------------------------

@approver.route(
    "/reports/<int:report_id>"
)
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

    return redirect(
        url_for("approver.dashboard")
    )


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

                flash(
                    error,
                    "danger"
                )

        return redirect(
            url_for(
                "approver.review_report",
                report_id=report.id
            )
        )

    return redirect(
        url_for("approver.dashboard")
    )


# --------------------------------------------------
# FORWARD APPROVED REPORT TO FINANCE
# --------------------------------------------------

@approver.route(
    "/reports/<int:report_id>/forward-to-finance",
    methods=["POST"]
)
@login_required
def forward_to_finance(report_id):

    require_approver()

    # Verify that the current approver is assigned
    # to this report.

    assignment = ReportApprover.query.filter_by(
        report_id=report_id,
        approver_id=current_user.id
    ).first()

    if not assignment:
        abort(403)

    # Retrieve the approved, active report.

    report = ExpenseReport.query.filter_by(
        id=report_id,
        status="approved",
        archived_at=None
    ).first_or_404()

    # Prevent an approver from forwarding their own report.

    if report.owner_id == current_user.id:
        abort(403)

    try:

        old_status = report.status

        # Update Finance forwarding information.

        report.status = "forwarded_to_finance"

        report.forwarded_to_finance_at = utc_now()

        report.forwarded_by_id = current_user.id

        # Record the status transition.

        history_entry = ReportHistory(
            report_id=report.id,
            actor_id=current_user.id,
            old_status=old_status,
            new_status="forwarded_to_finance",
            reason="Report forwarded to Finance for payment."
        )

        db.session.add(history_entry)

        db.session.commit()

        flash(
            f"Report #{report.id} has been forwarded to Finance successfully.",
            "success"
        )

    except Exception:

        db.session.rollback()

        flash(
            "Could not forward this report to Finance. Please try again.",
            "danger"
        )

    return redirect(
        url_for("approver.dashboard")
    )
