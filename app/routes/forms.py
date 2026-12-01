
from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    PasswordField,
    SubmitField,
    DateField
)
from wtforms.validators import DataRequired, Length


class RegistrationForm(FlaskForm):
    name = StringField(
        "Full Name",
        validators=[
            DataRequired(),
            Length(min=2, max=120)
        ]
    )

    email = StringField(
        "Email Address",
        validators=[
            DataRequired(),
            Length(max=150)
        ]
    )

    password = PasswordField(
        "Password",
        validators=[
            DataRequired(),
            Length(min=8, max=128)
        ]
    )

    submit = SubmitField("Create Account")


class LoginForm(FlaskForm):
    email = StringField(
        "Email Address",
        validators=[DataRequired()]
    )

    password = PasswordField(
        "Password",
        validators=[DataRequired()]
    )

    submit = SubmitField("Sign In")


class ExpenseReportForm(FlaskForm):
    title = StringField(
        "Report Title",
        validators=[
            DataRequired(),
            Length(min=3, max=200)
        ]
    )

    start_date = DateField(
        "Start Date",
        format="%Y-%m-%d",
        validators=[DataRequired()]
    )

    end_date = DateField(
        "End Date",
        format="%Y-%m-%d",
        validators=[DataRequired()]
    )

    submit = SubmitField("Create Draft Report")
