from functools import wraps

from dotenv import load_dotenv

load_dotenv()

import csv
from io import StringIO

from flask import Flask, Response, flash, redirect, render_template, request, session, url_for
from flask_wtf.csrf import CSRFProtect

from config import Config
from forms import ActionForm, ApplicationForm, GoalForm, LoginForm, RegisterForm, SkillForm, TaskForm
from models import Goal, JobApplication, Skill, Task, User, db


app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)
csrf = CSRFProtect(app)


def current_user():
    """Return the signed-in user, or None if no user is signed in."""
    user_id = session.get("user_id")
    return db.session.get(User, user_id) if user_id else None


def login_required(view):
    """Send visitors to login before opening private pages."""
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if current_user() is None:
            flash("Please log in to access your tracker.", "info")
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped_view


@app.context_processor
def inject_current_user():
    # Shared template values: every POST form, including logout, needs a CSRF token.
    return {"current_user": current_user(), "action_form": ActionForm()}


@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user():
        return redirect(url_for("dashboard"))

    form = RegisterForm()
    if form.validate_on_submit():
        email = form.email.data.lower().strip()
        if User.query.filter_by(email=email).first():
            form.email.errors.append("An account with this email already exists.")
        else:
            user = User(name=form.name.data.strip(), email=email)
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.commit()
            session["user_id"] = user.id
            flash("Welcome to SkillTrack. Your workspace is ready!", "success")
            return redirect(url_for("dashboard"))
    return render_template("register.html", form=form)


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user():
        return redirect(url_for("dashboard"))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.lower().strip()).first()
        if user and user.check_password(form.password.data):
            session.clear()
            session["user_id"] = user.id
            flash(f"Welcome back, {user.name.split()[0]}!", "success")
            return redirect(url_for("dashboard"))
        form.password.errors.append("Invalid email or password.")
    return render_template("login.html", form=form)


@app.post("/logout")
@login_required
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))


@app.route("/")
@login_required
def dashboard():
    user = current_user()
    skills = Skill.query.filter_by(user_id=user.id).order_by(Skill.created_at.desc()).all()
    tasks = Task.query.filter_by(user_id=user.id).order_by(Task.created_at.desc()).all()
    goals = Goal.query.filter_by(user_id=user.id).order_by(Goal.completed, Goal.target_date.asc().nullslast()).all()
    applications = JobApplication.query.filter_by(user_id=user.id).order_by(JobApplication.created_at.desc()).all()
    total_tasks = len(tasks)
    completed_tasks = sum(task.completed for task in tasks)
    progress = round((completed_tasks / total_tasks) * 100) if total_tasks else 0
    completed_goals = sum(goal.completed for goal in goals)
    # A simple transparent metric: 40% practice, 35% skills, 25% roadmap completion.
    readiness_score = min(100, round((progress * 0.40) + (min(len(skills), 8) / 8 * 35) + ((completed_goals / len(goals) * 25) if goals else 0)))
    category_counts = {category: sum(task.category == category for task in tasks) for category in ["DSA", "Python", "SQL", "Flask", "ML", "Interview"]}
    active_categories = [(name, count) for name, count in category_counts.items() if count]
    pipeline_counts = {stage: sum(application.status == stage for application in applications) for stage in ["Applied", "Online Assessment", "Interview", "Offer"]}

    return render_template(
        "dashboard.html", skills=skills, tasks=tasks, total_skills=len(skills),
        total_tasks=total_tasks, completed_tasks=completed_tasks, progress=progress,
        active_categories=active_categories, goals=goals, completed_goals=completed_goals,
        readiness_score=readiness_score, applications=applications, pipeline_counts=pipeline_counts,
        action_form=ActionForm(),
    )


@app.route("/skills/add", methods=["GET", "POST"])
@login_required
def add_skill():
    form = SkillForm()
    if form.validate_on_submit():
        skill = Skill(name=form.name.data.strip(), level=form.level.data, user_id=current_user().id)
        db.session.add(skill)
        db.session.commit()
        flash("Skill added to your growth plan.", "success")
        return redirect(url_for("dashboard"))
    return render_template("add_skill.html", form=form)


@app.route("/tasks/add", methods=["GET", "POST"])
@login_required
def add_task():
    form = TaskForm()
    if form.validate_on_submit():
        task = Task(title=form.title.data.strip(), category=form.category.data, user_id=current_user().id)
        db.session.add(task)
        db.session.commit()
        flash("Task added to your interview plan.", "success")
        return redirect(url_for("dashboard"))
    return render_template("add_task.html", form=form)


@app.route("/goals/add", methods=["GET", "POST"])
@login_required
def add_goal():
    form = GoalForm()
    if form.validate_on_submit():
        goal = Goal(title=form.title.data.strip(), goal_type=form.goal_type.data, target_date=form.target_date.data, user_id=current_user().id)
        db.session.add(goal)
        db.session.commit()
        flash("Goal added to your career roadmap.", "success")
        return redirect(url_for("dashboard"))
    return render_template("add_goal.html", form=form)


@app.route("/applications")
@login_required
def applications():
    items = JobApplication.query.filter_by(user_id=current_user().id).order_by(JobApplication.created_at.desc()).all()
    return render_template("applications.html", applications=items, action_form=ActionForm())


@app.route("/analytics")
@login_required
def analytics():
    user_id = current_user().id
    skills = Skill.query.filter_by(user_id=user_id).all()
    tasks = Task.query.filter_by(user_id=user_id).all()
    goals = Goal.query.filter_by(user_id=user_id).all()
    applications = JobApplication.query.filter_by(user_id=user_id).all()
    completed_tasks = sum(task.completed for task in tasks)
    task_progress = round(completed_tasks / len(tasks) * 100) if tasks else 0
    completed_goals = sum(goal.completed for goal in goals)
    goal_progress = round(completed_goals / len(goals) * 100) if goals else 0
    funnel = [(stage, sum(application.status == stage for application in applications)) for stage in ["Applied", "Online Assessment", "Interview", "Offer"]]
    active_applications = sum(count for _, count in funnel)
    interview_rate = round((dict(funnel)["Interview"] + dict(funnel)["Offer"]) / active_applications * 100) if active_applications else 0
    category_data = [(category, sum(task.category == category for task in tasks)) for category in ["DSA", "Python", "SQL", "Flask", "ML", "Interview"]]
    category_data = [(category, count) for category, count in category_data if count]
    max_category = max([count for _, count in category_data], default=1)
    return render_template("analytics.html", skills=skills, tasks=tasks, goals=goals, applications=applications, task_progress=task_progress, goal_progress=goal_progress, funnel=funnel, interview_rate=interview_rate, category_data=category_data, max_category=max_category)


@app.get("/applications/export")
@login_required
def export_applications():
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["Company", "Role", "Stage", "Applied date", "Job link"])
    applications = JobApplication.query.filter_by(user_id=current_user().id).order_by(JobApplication.created_at.desc()).all()
    for application in applications:
        writer.writerow([application.company, application.role, application.status, application.applied_date or "", application.job_link or ""])
    return Response(output.getvalue(), mimetype="text/csv", headers={"Content-Disposition": "attachment; filename=skilltrack-applications.csv"})


@app.route("/applications/add", methods=["GET", "POST"])
@login_required
def add_application():
    form = ApplicationForm()
    if form.validate_on_submit():
        application = JobApplication(company=form.company.data.strip(), role=form.role.data.strip(), status=form.status.data, applied_date=form.applied_date.data, job_link=form.job_link.data.strip() or None, user_id=current_user().id)
        db.session.add(application)
        db.session.commit()
        flash("Application added to your placement pipeline.", "success")
        return redirect(url_for("applications"))
    return render_template("add_application.html", form=form)


@app.post("/tasks/<int:task_id>/toggle")
@login_required
def toggle_task(task_id):
    task = db.get_or_404(Task, task_id)
    if task.user_id == current_user().id:
        task.completed = not task.completed
        db.session.commit()
        flash("Task status updated.", "success")
    return redirect(url_for("dashboard"))


@app.post("/skills/<int:skill_id>/delete")
@login_required
def delete_skill(skill_id):
    skill = db.get_or_404(Skill, skill_id)
    if skill.user_id == current_user().id:
        db.session.delete(skill)
        db.session.commit()
        flash("Skill deleted.", "success")
    return redirect(url_for("dashboard"))


@app.post("/tasks/<int:task_id>/delete")
@login_required
def delete_task(task_id):
    task = db.get_or_404(Task, task_id)
    if task.user_id == current_user().id:
        db.session.delete(task)
        db.session.commit()
        flash("Task deleted.", "success")
    return redirect(url_for("dashboard"))


@app.post("/goals/<int:goal_id>/toggle")
@login_required
def toggle_goal(goal_id):
    goal = db.get_or_404(Goal, goal_id)
    if goal.user_id == current_user().id:
        goal.completed = not goal.completed
        db.session.commit()
        flash("Roadmap goal updated.", "success")
    return redirect(url_for("dashboard"))


@app.post("/goals/<int:goal_id>/delete")
@login_required
def delete_goal(goal_id):
    goal = db.get_or_404(Goal, goal_id)
    if goal.user_id == current_user().id:
        db.session.delete(goal)
        db.session.commit()
        flash("Roadmap goal deleted.", "success")
    return redirect(url_for("dashboard"))


@app.post("/applications/<int:application_id>/status")
@login_required
def update_application_status(application_id):
    application = db.get_or_404(JobApplication, application_id)
    allowed_statuses = {"Applied", "Online Assessment", "Interview", "Offer", "Rejected"}
    new_status = request.form.get("status")
    if application.user_id == current_user().id and new_status in allowed_statuses:
        application.status = new_status
        db.session.commit()
        flash("Pipeline stage updated.", "success")
    return redirect(url_for("applications"))


@app.post("/applications/<int:application_id>/delete")
@login_required
def delete_application(application_id):
    application = db.get_or_404(JobApplication, application_id)
    if application.user_id == current_user().id:
        db.session.delete(application)
        db.session.commit()
        flash("Application deleted.", "success")
    return redirect(url_for("applications"))


with app.app_context():
    db.create_all()


if __name__ == "__main__":
    app.run(debug=True)
