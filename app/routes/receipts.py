
import os
from urllib.parse import urljoin, urlparse

from flask import (
    Blueprint,
    abort,
    current_app,
    redirect
)

from flask_login import login_required, current_user

from app import db
from app.models import ExpenseItem, ReportApprover

from app.receipt_utils import get_receipt_bucket


receipts = Blueprint(
    "receipts",
    __name__,
    url_prefix="/receipts"
)


SIGNED_URL_EXPIRY = 60 * 5  # 5 minutes

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".jpg",
    ".jpeg",
    ".png"
}


@receipts.route("/<int:item_id>")
@login_required
def view_receipt(item_id):

    # Find the expense item.
    item = db.session.get(ExpenseItem, item_id)

    if item is None or not item.receipt_path:
        abort(404)

    report = item.report

    if report is None or report.archived_at is not None:
        abort(404)

    # Check authorization.
    allowed = False

    if current_user.role == "employee":

        allowed = (
            report.owner_id == current_user.id
        )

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

    # Validate the stored filename.
    filename = item.receipt_path

    if (
        not filename
        or os.path.basename(filename) != filename
    ):
        abort(404)

    extension = os.path.splitext(filename)[1].lower()

    if extension not in ALLOWED_EXTENSIONS:
        abort(404)

    # Generate a short-lived signed URL.
    try:
        bucket = get_receipt_bucket()

        response = bucket.create_signed_url(
            filename,
            SIGNED_URL_EXPIRY
        )

        signed_url = (
            response.get("signedURL")
            or response.get("signedUrl")
        )

        if not signed_url:
            current_app.logger.error(
                "Supabase did not return a signed receipt URL."
            )
            abort(502)

        # Some SDK responses may return a relative URL.
        if signed_url.startswith("/"):
            signed_url = urljoin(
                current_app.config["SUPABASE_URL"].rstrip("/") + "/",
                signed_url.lstrip("/")
            )

        # Ensure the generated URL belongs to our Supabase project.
        expected_host = urlparse(
            current_app.config["SUPABASE_URL"]
        ).netloc

        actual_host = urlparse(signed_url).netloc

        if actual_host != expected_host:
            current_app.logger.error(
                "Unexpected host in signed receipt URL."
            )
            abort(502)

        return redirect(signed_url)

    except Exception:
        current_app.logger.exception(
            "Could not generate signed receipt URL."
        )
        abort(502)
