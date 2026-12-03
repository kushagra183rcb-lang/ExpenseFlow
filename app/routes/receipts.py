
import os
import mimetypes

from flask import (
    Blueprint,
    abort,
    current_app,
    send_from_directory
)
from flask_login import login_required, current_user

from app import db
from app.models import ExpenseItem, ReportApprover


receipts = Blueprint("receipts", __name__, url_prefix="/receipts")


@receipts.route("/<int:item_id>")
@login_required
def view_receipt(item_id):

    # Find the expense item
    item = db.session.get(ExpenseItem, item_id)

    if item is None or not item.receipt_path:
        abort(404)

    report = item.report

    if report is None or report.archived_at is not None:
        abort(404)

    # Only the employee who owns the report or an assigned approver
    # may access its receipt.
    allowed = False

    if current_user.role == "employee":
        allowed = report.owner_id == current_user.id

    elif current_user.role == "approver":
        assignment = ReportApprover.query.filter_by(
            report_id=report.id,
            approver_id=current_user.id
        ).first()

        allowed = (
            assignment is not None
            and report.status == "submitted"
            and report.owner_id != current_user.id
        )

    if not allowed:
        abort(403)

    # Validate the stored filename before serving it.
    filename = item.receipt_path

    if os.path.basename(filename) != filename:
        abort(404)

    extension = os.path.splitext(filename)[1].lower()

    allowed_extensions = {".pdf", ".jpg", ".jpeg", ".png"}

    if extension not in allowed_extensions:
        abort(404)

    receipt_folder = current_app.config["RECEIPT_FOLDER"]

    mimetype, _ = mimetypes.guess_type(filename)

    return send_from_directory(
        receipt_folder,
        filename,
        mimetype=mimetype or "application/octet-stream",
        as_attachment=False,
        max_age=0
    )
