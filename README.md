# SkillTrack

SkillTrack is a beginner-friendly Flask web app for tracking skills and interview-preparation tasks. It uses PostgreSQL, Flask-SQLAlchemy, Flask-WTF, Jinja templates, and CSS.

## Features

- Dashboard with skill, task, completion, and progress totals
- Add skills with a level
- Add preparation tasks with a category
- Mark tasks complete or incomplete
- Delete skills and tasks
- Secure account registration and login with hashed passwords
- Private skill and task data for every user

## Local setup

1. Create and activate a virtual environment.
2. Install dependencies with `pip install -r requirements.txt`.
3. Create a PostgreSQL database named `skilltrack`.
4. Copy `.env.example` to `.env`, then set `DATABASE_URL` and `SECRET_KEY`.
5. Run `flask --app app run --debug`.

Open http://127.0.0.1:5000 in your browser. Tables are created automatically on first start; then create your own account.

## PostgreSQL connection example

```env
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/skilltrack
```

## Deploying to Render

1. Push this project to GitHub.
2. Create a PostgreSQL database in Render and copy its Internal Database URL.
3. Create a new Render Web Service from the repository.
4. Set build command to `pip install -r requirements.txt`.
5. Set start command to `gunicorn app:app`.
6. Add `DATABASE_URL` (from Render PostgreSQL) and a secure `SECRET_KEY` in Environment settings.
