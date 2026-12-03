
from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    PasswordField,
    SubmitField,
    DateField,
    DecimalField,
    SelectField,
    SelectMultipleField,
    TextAreaField,
    FileField
)
from wtforms.validators import (
    DataRequired,
    Length,
    NumberRange
)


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


class ExpenseItemForm(FlaskForm):
    expense_date = DateField(
        "Expense Date",
        format="%Y-%m-%d",
        validators=[DataRequired()]
    )

    amount = DecimalField(
        "Amount (₹)",
        places=2,
        validators=[
            DataRequired(),
            NumberRange(
                min=0.01,
                max=9999999999.99,
                message="Amount must be greater than zero."
            )
        ]
    )

    category = SelectField(
        "Category",
        choices=[
            ("travel", "Travel"),
            ("accommodation", "Accommodation"),
            ("meals", "Meals"),
            ("transportation", "Transportation"),
            ("office_supplies", "Office Supplies"),
            ("communication", "Communication"),
            ("other", "Other")
        ],
        validators=[DataRequired()]
    )

    description = TextAreaField(
        "Description",
        validators=[
            DataRequired(),
            Length(min=3, max=500)
        ]
    )

    receipt = FileField(
        "Upload Receipt (PDF, JPG, JPEG or PNG)"
    )

    submit = SubmitField("Save Expense")


class SubmitReportForm(FlaskForm):
    approver_ids = SelectMultipleField(
        "Select Approvers",
        coerce=int,
        validators=[
            DataRequired(
                message="Please select at least one approver."
            )
        ]
    )

    submit = SubmitField("Submit for Approval")


class RejectReportForm(FlaskForm):
    reason = TextAreaField(
        "Reason for Rejection",
        validators=[
            DataRequired(message="A rejection reason is required."),
            Length(
                min=5,
                max=2000,
                message="The rejection reason must be between 5 and 2000 characters."
            )
        ]
    )

    submit = SubmitField("Reject Report")


class CommentForm(FlaskForm):
    comment = TextAreaField(
        "Write a Comment",
        validators=[
            DataRequired(message="Please enter a comment."),
            Length(
                min=1,
                max=2000,
                message="Comments must not exceed 2000 characters."
            )
        ]
    )

    submit = SubmitField("Post Comment")
