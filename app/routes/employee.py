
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
from flask_wtf import FlaskForm

from app import db
from app.models import ExpenseReport, ExpenseItem
from app.routes.forms import ExpenseReportForm, ExpenseItemForm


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
# ADD EXPENSE ITEM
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
            try:
                item = ExpenseItem(
                    report_id=report.id,
                    expense_date=expense_date,
                    amount=amount,
                    category=category,
                    description=description
                )

                db.session.add(item)
                db.session.flush()

                report.update_total()
                db.session.commit()

                flash("Expense added successfully!", "success")

                return redirect(
                    url_for(
                        "employee.report_details",
                        report_id=report.id
                    )
                )

            except Exception:
                db.session.rollback()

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
# EDIT EXPENSE ITEM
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
            try:
                item.expense_date = expense_date
                item.amount = amount
                item.category = category
                item.description = description

                report.update_total()
                db.session.commit()

                flash("Expense updated successfully!", "success")

                return redirect(
                    url_for(
                        "employee.report_details",
                        report_id=report.id
                    )
                )

            except Exception:
                db.session.rollback()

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
# DELETE EXPENSE ITEM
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

            flash("Expense deleted successfully!", "success")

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
