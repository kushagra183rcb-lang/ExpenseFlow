
from flask import (
    Blueprint,
    abort,
    redirect,
    url_for,
    flash,
    render_template
)
from flask_login import login_required, current_user

from app import db
from app.models import (
    ExpenseReport,
    ReportApprover,
    ReportComment,
    utc_now
)
from app.routes.forms import CommentForm


discussion = Blueprint(
    "discussion",
    __name__,
    url_prefix="/discussion"
)


@discussion.app_context_processor
def inject_comment_form():
    return {"comment_form": CommentForm()}


def get_discussion_report(report_id):

    if current_user.role == "employee":

        return ExpenseReport.query.filter_by(
            id=report_id,
            owner_id=current_user.id,
            archived_at=None
        ).first_or_404()

    if current_user.role == "approver":

        assignment = ReportApprover.query.filter_by(
            report_id=report_id,
            approver_id=current_user.id
        ).first()

        if not assignment:
            abort(403)

        report = ExpenseReport.query.filter_by(
            id=report_id,
            archived_at=None
        ).first_or_404()

        if report.owner_id == current_user.id:
            abort(403)

        return report

    abort(403)


@discussion.route("/reports/<int:report_id>")
@login_required
def view_discussion(report_id):

    report = get_discussion_report(report_id)

    return render_template(
        "discussion/view.html",
        report=report
    )


@discussion.route(
    "/reports/<int:report_id>/comment",
    methods=["POST"]
)
@login_required
def add_comment(report_id):

    report = get_discussion_report(report_id)
    form = CommentForm()

    if form.validate_on_submit():

        comment_text = form.comment.data.strip()

        if not comment_text:
            flash(
                "Please enter a comment before posting.",
                "danger"
            )

        elif len(comment_text) > 2000:
            flash(
                "Comments cannot exceed 2000 characters.",
                "danger"
            )

        else:
            try:
                comment = ReportComment(
                    report_id=report.id,
                    user_id=current_user.id,
                    comment=comment_text,
                    created_at=utc_now()
                )

                db.session.add(comment)
                db.session.commit()

                flash(
                    "Your comment was posted successfully.",
                    "success"
                )

            except Exception:
                db.session.rollback()

                flash(
                    "Could not post your comment. Please try again.",
                    "danger"
                )

    else:
        for errors in form.errors.values():
            for error in errors:
                flash(error, "danger")

    if current_user.role == "employee":
        return redirect(
            url_for(
                "employee.report_details",
                report_id=report.id
            )
        )

    if report.status == "submitted":
        return redirect(
            url_for(
                "approver.review_report",
                report_id=report.id
            )
        )

    return redirect(
        url_for(
            "discussion.view_discussion",
            report_id=report.id
        )
    )
