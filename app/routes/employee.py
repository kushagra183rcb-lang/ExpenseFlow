
from decimal import Decimal

from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    flash,
    abort,
    request
)
from flask_login import login_required, current_user
from sqlalchemy import func
from flask_wtf import FlaskForm

from app import db
from app.models import (
    ExpenseReport,
    ExpenseItem,
    User,
    ReportApprover,
    ReportHistory,
    utc_now
)
from app.routes.forms import (
    ExpenseReportForm,
    ExpenseItemForm,
    SubmitReportForm
)
from app.receipt_utils import save_receipt, delete_receipt


employee = Blueprint("employee", __name__, url_prefix="/employee")


# --------------------------------------------------
# EMPLOYEE BLUEPRINT ACCESS CONTROL
# --------------------------------------------------

@employee.before_request
def require_employee_role():
    if current_user.is_authenticated and current_user.role != "employee":
        abort(403)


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

    # EXPENSE CATEGORY ANALYTICS

    category_rows = (
        db.session.query(
            ExpenseItem.category,
            func.sum(ExpenseItem.amount).label("total")
        )
        .join(
            ExpenseReport,
            ExpenseReport.id == ExpenseItem.report_id
        )
        .filter(
            ExpenseReport.owner_id == current_user.id,
            ExpenseReport.archived_at.is_(None)
        )
        .group_by(ExpenseItem.category)
        .order_by(func.sum(ExpenseItem.amount).desc())
        .all()
    )

    category_labels = [
        row.category for row in category_rows
    ]

    category_values = [
        float(row.total) for row in category_rows
    ]

    # MONTHLY EXPENSE ANALYTICS

    monthly_rows = (
        db.session.query(
            func.year(ExpenseItem.expense_date).label("year"),
            func.month(ExpenseItem.expense_date).label("month"),
            func.sum(ExpenseItem.amount).label("total")
        )
        .join(
            ExpenseReport,
            ExpenseReport.id == ExpenseItem.report_id
        )
        .filter(
            ExpenseReport.owner_id == current_user.id,
            ExpenseReport.archived_at.is_(None)
        )
        .group_by(
            func.year(ExpenseItem.expense_date),
            func.month(ExpenseItem.expense_date)
        )
        .order_by(
            func.year(ExpenseItem.expense_date),
            func.month(ExpenseItem.expense_date)
        )
        .all()
    )

    month_names = [
        "January", "February", "March",
        "April", "May", "June",
        "July", "August", "September",
        "October", "November", "December"
    ]

    monthly_rows = monthly_rows[-6:]

    monthly_labels = [
        f"{month_names[int(row.month) - 1]} {row.year}"
        for row in monthly_rows
    ]

    monthly_values = [
        float(row.total) for row in monthly_rows
    ]

    # SEARCH, FILTER AND SORT

    search_query = request.args.get("q", "").strip()
    selected_status = request.args.get("status", "all")

    allowed_statuses = [
        "all",
        "draft",
        "submitted",
        "approved",
        "paid"
    ]

    if selected_status not in allowed_statuses:
        selected_status = "all"

    selected_sort = request.args.get("sort", "newest")

    allowed_sorts = [
        "newest",
        "oldest",
        "amount_high",
        "amount_low"
    ]

    if selected_sort not in allowed_sorts:
        selected_sort = "newest"

    try:
        per_page = int(request.args.get("per_page", 5))
    except (TypeError, ValueError):
        per_page = 5

    if per_page not in [5, 10]:
        per_page = 5

    try:
        page = int(request.args.get("page", 1))
    except (TypeError, ValueError):
        page = 1

    if page < 1:
        page = 1

    if search_query:
        reports = reports.filter(
            ExpenseReport.title.ilike(f"%{search_query}%")
        )

    if selected_status != "all":
        reports = reports.filter_by(status=selected_status)

    if selected_sort == "newest":
        reports = reports.order_by(
            ExpenseReport.created_at.desc(),
            ExpenseReport.id.desc()
        )

    elif selected_sort == "oldest":
        reports = reports.order_by(
            ExpenseReport.created_at.asc(),
            ExpenseReport.id.asc()
        )

    elif selected_sort == "amount_high":
        reports = reports.order_by(
            ExpenseReport.total_amount.desc(),
            ExpenseReport.id.desc()
        )

    elif selected_sort == "amount_low":
        reports = reports.order_by(
            ExpenseReport.total_amount.asc(),
            ExpenseReport.id.asc()
        )

    # PAGINATION

    reports_pagination = reports.paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )

    recent_reports = reports_pagination.items

    return render_template(
        "employee/dashboard.html",
        total_reports=total_reports,
        draft_reports=draft_reports,
        pending_reports=pending_reports,
        approved_reports=approved_reports,
        paid_reports=paid_reports,
        reimbursement_due=reimbursement_due,
        paid_total=paid_total,
        recent_reports=recent_reports,
        reports_pagination=reports_pagination,
        search_query=search_query,
        selected_status=selected_status,
        selected_sort=selected_sort,
        per_page=per_page,
        category_labels=category_labels,
        category_values=category_values,
        monthly_labels=monthly_labels,
        monthly_values=monthly_values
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
# GET AN EMPLOYEE'S ACTIVE REPORT
# --------------------------------------------------

def get_owned_report(report_id):

    return ExpenseReport.query.filter_by(
        id=report_id,
        owner_id=current_user.id,
        archived_at=None
    ).first_or_404()


# --------------------------------------------------
# CHECK WHETHER REPORT CAN BE MODIFIED
# --------------------------------------------------

def report_is_editable(report):

    if report.status != "draft":
        flash(
            "Expenses can only be changed while the report is in Draft status.",
            "warning"
        )
        return False

    return True


# --------------------------------------------------
# EXPENSE REPORT DETAILS
# --------------------------------------------------

@employee.route("/reports/<int:report_id>")
@login_required
def report_details(report_id):

    report = get_owned_report(report_id)
    delete_form = FlaskForm()

    return render_template(
        "employee/report_details.html",
        report=report,
        delete_form=delete_form
    )


# --------------------------------------------------
# SUBMIT EXPENSE REPORT FOR APPROVAL
# --------------------------------------------------

@employee.route(
    "/reports/<int:report_id>/submit",
    methods=["GET", "POST"]
)
@login_required
def submit_report(report_id):

    report = get_owned_report(report_id)

    if report.status != "draft":
        flash(
            "Only Draft reports can be submitted.",
            "warning"
        )
        return redirect(
            url_for("employee.report_details", report_id=report.id)
        )

    form = SubmitReportForm()

    available_approvers = User.query.filter(
        User.role == "approver",
        User.id != current_user.id
    ).order_by(User.name.asc()).all()

    form.approver_ids.choices = [
        (approver.id, f"{approver.name} ({approver.email})")
        for approver in available_approvers
    ]

    if form.validate_on_submit():

        report.update_total()

        if not report.items:
            flash(
                "Add at least one expense before submitting the report.",
                "danger"
            )

        elif report.total_amount <= Decimal("0.00"):
            flash(
                "The report total must be greater than zero.",
                "danger"
            )

        else:
            selected_ids = form.approver_ids.data

            valid_approvers = User.query.filter(
                User.id.in_(selected_ids),
                User.role == "approver",
                User.id != current_user.id
            ).all()

            valid_ids = {approver.id for approver in valid_approvers}

            if (
                not selected_ids
                or len(selected_ids) != len(set(selected_ids))
                or valid_ids != set(selected_ids)
            ):
                flash(
                    "One or more selected approvers are invalid. Please select valid approvers.",
                    "danger"
                )

            else:
                try:
                    old_status = report.status

                    for assignment in list(report.approver_assignments):
                        db.session.delete(assignment)

                    db.session.flush()

                    for approver in valid_approvers:
                        assignment = ReportApprover(
                            report_id=report.id,
                            approver_id=approver.id
                        )
                        db.session.add(assignment)

                    report.status = "submitted"
                    report.submitted_at = utc_now()

                    history_entry = ReportHistory(
                        report_id=report.id,
                        actor_id=current_user.id,
                        old_status=old_status,
                        new_status="submitted",
                        reason=None
                    )

                    db.session.add(history_entry)
                    db.session.commit()

                    flash(
                        "Your expense report has been submitted for approval.",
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
                        "Could not submit the report. Please try again.",
                        "danger"
                    )

    return render_template(
        "employee/submit_report.html",
        form=form,
        report=report,
        available_approvers=available_approvers
    )


# --------------------------------------------------
# ADD EXPENSE ITEM WITH OPTIONAL RECEIPT
# --------------------------------------------------

@employee.route(
    "/reports/<int:report_id>/expenses/new",
    methods=["GET", "POST"]
)
@login_required
def add_expense(report_id):

    report = get_owned_report(report_id)

    if not report_is_editable(report):
        return redirect(
            url_for("employee.report_details", report_id=report.id)
        )

    form = ExpenseItemForm()

    if form.validate_on_submit():

        expense_date = form.expense_date.data
        amount = form.amount.data
        category = form.category.data
        description = form.description.data.strip()

        if not (report.start_date <= expense_date <= report.end_date):
            flash(
                "Expense date must fall within the report's date range.",
                "danger"
            )

        elif amount is None or amount <= Decimal("0.00"):
            flash(
                "Expense amount must be greater than zero.",
                "danger"
            )

        elif not description:
            flash(
                "Please enter an expense description.",
                "danger"
            )

        else:
            saved_receipt = None

            try:
                # Save receipt only if the employee selected a file.
                if form.receipt.data and form.receipt.data.filename:
                    saved_receipt = save_receipt(form.receipt.data)

                item = ExpenseItem(
                    report_id=report.id,
                    expense_date=expense_date,
                    amount=amount,
                    category=category,
                    description=description,
                    receipt_path=saved_receipt
                )

                db.session.add(item)
                db.session.flush()

                report.update_total()
                db.session.commit()

                flash(
                    "Expense added successfully!",
                    "success"
                )

                return redirect(
                    url_for(
                        "employee.report_details",
                        report_id=report.id
                    )
                )

            except ValueError as error:
                db.session.rollback()

                if saved_receipt:
                    delete_receipt(saved_receipt)

                flash(str(error), "danger")

            except Exception:
                db.session.rollback()

                if saved_receipt:
                    delete_receipt(saved_receipt)

                flash(
                    "Could not add the expense. Please try again.",
                    "danger"
                )

    return render_template(
        "employee/add_expense.html",
        form=form,
        report=report
    )


# --------------------------------------------------
# EDIT EXPENSE ITEM AND REPLACE RECEIPT
# --------------------------------------------------

@employee.route(
    "/reports/<int:report_id>/expenses/<int:item_id>/edit",
    methods=["GET", "POST"]
)
@login_required
def edit_expense(report_id, item_id):

    report = get_owned_report(report_id)

    if not report_is_editable(report):
        return redirect(
            url_for("employee.report_details", report_id=report.id)
        )

    item = ExpenseItem.query.filter_by(
        id=item_id,
        report_id=report.id
    ).first_or_404()

    form = ExpenseItemForm()

    if form.validate_on_submit():

        expense_date = form.expense_date.data
        amount = form.amount.data
        category = form.category.data
        description = form.description.data.strip()

        if not (report.start_date <= expense_date <= report.end_date):
            flash(
                "Expense date must fall within the report's date range.",
                "danger"
            )

        elif amount is None or amount <= Decimal("0.00"):
            flash(
                "Expense amount must be greater than zero.",
                "danger"
            )

        elif not description:
            flash(
                "Please enter an expense description.",
                "danger"
            )

        else:
            new_receipt = None
            old_receipt = item.receipt_path

            try:
                # Upload a replacement only if a new file was selected.
                if form.receipt.data and form.receipt.data.filename:
                    new_receipt = save_receipt(form.receipt.data)

                item.expense_date = expense_date
                item.amount = amount
                item.category = category
                item.description = description

                if new_receipt:
                    item.receipt_path = new_receipt

                report.update_total()
                db.session.commit()

                # Delete the old file only after the database commit succeeds.
                if new_receipt and old_receipt:
                    delete_receipt(old_receipt)

                flash(
                    "Expense updated successfully!",
                    "success"
                )

                return redirect(
                    url_for(
                        "employee.report_details",
                        report_id=report.id
                    )
                )

            except ValueError as error:
                db.session.rollback()

                if new_receipt:
                    delete_receipt(new_receipt)

                flash(str(error), "danger")

            except Exception:
                db.session.rollback()

                if new_receipt:
                    delete_receipt(new_receipt)

                flash(
                    "Could not update the expense. Please try again.",
                    "danger"
                )

    elif not form.is_submitted():

        form.expense_date.data = item.expense_date
        form.amount.data = item.amount
        form.category.data = item.category
        form.description.data = item.description

    return render_template(
        "employee/edit_expense.html",
        form=form,
        report=report,
        item=item
    )


# --------------------------------------------------
# DELETE EXPENSE ITEM AND ITS RECEIPT
# --------------------------------------------------

@employee.route(
    "/reports/<int:report_id>/expenses/<int:item_id>/delete",
    methods=["POST"]
)
@login_required
def delete_expense(report_id, item_id):

    report = get_owned_report(report_id)

    if not report_is_editable(report):
        return redirect(
            url_for("employee.report_details", report_id=report.id)
        )

    item = ExpenseItem.query.filter_by(
        id=item_id,
        report_id=report.id
    ).first_or_404()

    delete_form = FlaskForm()

    if delete_form.validate_on_submit():

        receipt_to_delete = item.receipt_path

        try:
            db.session.delete(item)
            db.session.flush()

            remaining_total = db.session.query(
                func.coalesce(func.sum(ExpenseItem.amount), 0)
            ).filter(
                ExpenseItem.report_id == report.id
            ).scalar()

            report.total_amount = Decimal(str(remaining_total))

            db.session.commit()

            # Delete receipt after successful database commit.
            if receipt_to_delete:
                delete_receipt(receipt_to_delete)

            flash(
                "Expense deleted successfully!",
                "success"
            )

        except Exception:
            db.session.rollback()

            flash(
                "Could not delete the expense. Please try again.",
                "danger"
            )

    else:
        flash(
            "Invalid delete request. Please try again.",
            "danger"
        )

    return redirect(
        url_for(
            "employee.report_details",
            report_id=report.id
        )
    )


# --------------------------------------------------
# ARCHIVE EXPENSE REPORT
# --------------------------------------------------

@employee.route("/reports/<int:report_id>/archive", methods=["POST"])
@login_required
def archive_report(report_id):

    form = FlaskForm()

    if not form.validate_on_submit():
        flash("Invalid request. Please try again.", "danger")
        return redirect(url_for("employee.dashboard"))

    report = ExpenseReport.query.filter_by(
        id=report_id,
        owner_id=current_user.id,
        archived_at=None
    ).first_or_404()

    if report.status == "submitted":
        flash(
            "Submitted reports cannot be archived.",
            "warning"
        )
        return redirect(
            url_for("employee.report_details", report_id=report.id)
        )

    report.archived_at = utc_now()

    db.session.commit()

    flash(
        "Expense report archived successfully.",
        "success"
    )

    return redirect(url_for("employee.dashboard"))


# --------------------------------------------------
# RESTORE EXPENSE REPORT
# --------------------------------------------------

@employee.route("/reports/<int:report_id>/restore", methods=["POST"])
@login_required
def restore_report(report_id):

    form = FlaskForm()

    if not form.validate_on_submit():
        flash("Invalid request. Please try again.", "danger")
        return redirect(url_for("employee.dashboard"))

    report = ExpenseReport.query.filter(
        ExpenseReport.id == report_id,
        ExpenseReport.owner_id == current_user.id,
        ExpenseReport.archived_at.isnot(None)
    ).first_or_404()

    report.archived_at = None

    db.session.commit()

    flash(
        "Expense report restored successfully.",
        "success"
    )

    return redirect(url_for("employee.dashboard"))


# --------------------------------------------------
# VIEW ARCHIVED EXPENSE REPORTS
# --------------------------------------------------

@employee.route("/archived-reports")
@login_required
def archived_reports():

    reports = ExpenseReport.query.filter(
        ExpenseReport.owner_id == current_user.id,
        ExpenseReport.archived_at.isnot(None)
    ).order_by(
        ExpenseReport.archived_at.desc()
    ).all()

    return render_template(
        "employee/archived_reports.html",
        reports=reports
    )
