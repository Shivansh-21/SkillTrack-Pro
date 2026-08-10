import os


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "change-this-secret-key-in-production")

    # Render and some older hosting services use postgres://; SQLAlchemy needs postgresql://.
    database_url = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/skilltrack")
    SQLALCHEMY_DATABASE_URI = database_url.replace("postgres://", "postgresql://", 1)
    SQLALCHEMY_TRACK_MODIFICATIONS = False
