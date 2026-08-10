from flask_wtf import FlaskForm
from wtforms import DateField, PasswordField, SelectField, StringField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Optional


class ActionForm(FlaskForm):
    """Provides a CSRF token for small dashboard action buttons."""


class RegisterForm(FlaskForm):
    name = StringField("Full name", validators=[DataRequired(), Length(min=2, max=100)])
    email = StringField("Email address", validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=8, max=128)])
    confirm_password = PasswordField("Confirm password", validators=[DataRequired(), EqualTo("password", message="Passwords must match.")])
    submit = SubmitField("Create my workspace")


class LoginForm(FlaskForm):
    email = StringField("Email address", validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Sign in")


class SkillForm(FlaskForm):
    name = StringField("Skill name", validators=[DataRequired(), Length(max=120)])
    level = SelectField("Level", choices=[("Beginner", "Beginner"), ("Intermediate", "Intermediate"), ("Advanced", "Advanced")], validators=[DataRequired()])
    submit = SubmitField("Add skill")


class TaskForm(FlaskForm):
    title = StringField("Task title", validators=[DataRequired(), Length(max=200)])
    category = SelectField("Category", choices=[("DSA", "DSA"), ("Python", "Python"), ("SQL", "SQL"), ("Flask", "Flask"), ("ML", "ML"), ("Interview", "Interview")], validators=[DataRequired()])
    submit = SubmitField("Add task")


class GoalForm(FlaskForm):
    title = StringField("Goal title", validators=[DataRequired(), Length(max=180)])
    goal_type = SelectField("Goal area", choices=[("Placement", "Placement"), ("Career", "Career"), ("Portfolio", "Portfolio"), ("Competitive Programming", "Competitive Programming"), ("Higher Studies", "Higher Studies")], validators=[DataRequired()])
    target_date = DateField("Target date (optional)", format="%Y-%m-%d", validators=[Optional()])
    submit = SubmitField("Add to roadmap")


APPLICATION_STATUSES = [("Applied", "Applied"), ("Online Assessment", "Online Assessment"), ("Interview", "Interview"), ("Offer", "Offer"), ("Rejected", "Rejected")]


class ApplicationForm(FlaskForm):
    company = StringField("Company", validators=[DataRequired(), Length(max=120)])
    role = StringField("Role", validators=[DataRequired(), Length(max=140)])
    status = SelectField("Current stage", choices=APPLICATION_STATUSES, validators=[DataRequired()])
    applied_date = DateField("Application date (optional)", format="%Y-%m-%d", validators=[Optional()])
    job_link = StringField("Job link (optional)", validators=[Optional(), Length(max=500)])
    submit = SubmitField("Add application")


class ApplicationStatusForm(FlaskForm):
    status = SelectField("Stage", choices=APPLICATION_STATUSES, validators=[DataRequired()])
    submit = SubmitField("Update")
