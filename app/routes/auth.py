
import re

from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    flash,
    get_flashed_messages
)

from flask_login import (
    login_user,
    logout_user,
    login_required,
    current_user
)

from app import db
from app.models import User
from app.routes.forms import RegistrationForm, LoginForm


auth = Blueprint("auth", __name__)


# --------------------------------------------------
# ROLE-BASED DASHBOARD REDIRECTION
# --------------------------------------------------

def get_dashboard_url(user):

    if user.role == "finance":
        return url_for("finance.dashboard")

    if user.role == "approver":
        return url_for("approver.dashboard")

    return url_for("employee.dashboard")


# --------------------------------------------------
# HOME ROUTE
# --------------------------------------------------

@auth.route("/")
def home():

    if current_user.is_authenticated:
        return redirect(get_dashboard_url(current_user))

    return redirect(url_for("auth.login"))


# --------------------------------------------------
# REGISTRATION ROUTE
# --------------------------------------------------

@auth.route("/register", methods=["GET", "POST"])
def register():

    if current_user.is_authenticated:
        return redirect(url_for("auth.home"))

    form = RegistrationForm()

    if form.validate_on_submit():

        name = form.name.data.strip()
        email = form.email.data.strip().lower()
        password = form.password.data

        email_pattern = (
            r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+"
            r"@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+"
        )

        if not re.fullmatch(email_pattern, email):
            flash(
                "Please enter a valid email address.",
                "danger"
            )

            return render_template(
                "auth/register.html",
                form=form
            )

        existing_user = User.query.filter_by(
            email=email
        ).first()

        if existing_user:
            flash(
                "An account with this email already exists.",
                "warning"
            )

            return render_template(
                "auth/register.html",
                form=form
            )

        # Public registration can create employees only.
        user = User(
            name=name,
            email=email,
            role="employee"
        )

        user.set_password(password)

        try:
            db.session.add(user)
            db.session.commit()

            flash(
                "Account created successfully! Please log in.",
                "success"
            )

            return redirect(url_for("auth.login"))

        except Exception:
            db.session.rollback()

            flash(
                "Registration failed. Please try again.",
                "danger"
            )

    return render_template(
        "auth/register.html",
        form=form
    )


# --------------------------------------------------
# LOGIN ROUTE
# --------------------------------------------------

@auth.route("/login", methods=["GET", "POST"])
def login():

    if current_user.is_authenticated:
        return redirect(get_dashboard_url(current_user))

    form = LoginForm()

    if form.validate_on_submit():

        email = form.email.data.strip().lower()
        password = form.password.data

        user = User.query.filter_by(
            email=email
        ).first()

        if user and user.check_password(password):

            login_user(user)

            flash(
                f"Welcome back, {user.name}!",
                "success"
            )

            return redirect(get_dashboard_url(user))

        flash(
            "Invalid email or password.",
            "danger"
        )

    return render_template(
        "auth/login.html",
        form=form
    )


# --------------------------------------------------
# LOGOUT ROUTE
# --------------------------------------------------

@auth.route("/logout", methods=["POST"])
@login_required
def logout():

    get_flashed_messages()

    logout_user()

    flash(
        "You have been logged out successfully.",
        "success"
    )

    return redirect(url_for("auth.login"))


# --------------------------------------------------
# ACCOUNT ROUTE
# --------------------------------------------------

@auth.route("/account")
@login_required
def account():

    return render_template("account.html")
