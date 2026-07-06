import re

from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    PasswordField,
    TextAreaField,
    DateTimeLocalField,
    SelectField,
)
from wtforms.validators import DataRequired, Length, EqualTo, Regexp, ValidationError

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def valid_email(form, field):
    """Lightweight, offline email format check (no DNS/deliverability lookups,
    so it works for internal domains and in network-restricted environments)."""
    if not field.data or not EMAIL_RE.match(field.data.strip()):
        raise ValidationError("Enter a valid email address.")


class SignupForm(FlaskForm):
    full_name = StringField("Full name", validators=[DataRequired(), Length(max=120)])
    email = StringField("Email address", validators=[DataRequired(), valid_email, Length(max=150)])
    voter_id = StringField(
        "Voter ID",
        validators=[
            DataRequired(),
            Length(min=4, max=30),
            Regexp(r"^[A-Za-z0-9\-]+$", message="Voter ID may only contain letters, numbers and dashes."),
        ],
    )
    password = PasswordField("Password", validators=[DataRequired(), Length(min=8)])
    confirm_password = PasswordField(
        "Confirm password",
        validators=[DataRequired(), EqualTo("password", message="Passwords must match.")],
    )


class LoginForm(FlaskForm):
    email = StringField("Email address", validators=[DataRequired(), valid_email])
    password = PasswordField("Password", validators=[DataRequired()])


class ElectionForm(FlaskForm):
    title = StringField("Election title", validators=[DataRequired(), Length(max=150)])
    description = TextAreaField("Description", validators=[Length(max=2000)])
    start_date = DateTimeLocalField(
        "Voting opens", format="%Y-%m-%dT%H:%M", validators=[DataRequired()]
    )
    end_date = DateTimeLocalField(
        "Voting closes", format="%Y-%m-%dT%H:%M", validators=[DataRequired()]
    )


class CandidateForm(FlaskForm):
    name = StringField("Candidate name", validators=[DataRequired(), Length(max=120)])
    party = StringField("Party / Affiliation", validators=[Length(max=120)])
    bio = TextAreaField("Short bio", validators=[Length(max=1000)])
    color = SelectField(
        "Ballot color",
        choices=[
            ("#1B2A4A", "Ink Blue"),
            ("#C9A227", "Gold"),
            ("#2F6F4E", "Forest Green"),
            ("#8C3B3B", "Brick Red"),
            ("#5B4B8A", "Violet"),
            ("#0F7C8C", "Teal"),
        ],
        default="#1B2A4A",
    )
