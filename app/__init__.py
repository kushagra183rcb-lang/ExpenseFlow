
import os

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect

from datetime import timezone
from zoneinfo import ZoneInfo


db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
csrf = CSRFProtect()


# Indian Standard Time
IST = ZoneInfo("Asia/Kolkata")


def to_ist(value):
    if value is None:
        return None

    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)

    return value.astimezone(IST)


@login_manager.user_loader
def load_user(user_id):
    from app.models import User
    return db.session.get(User, int(user_id))


def create_app():

    app = Flask(__name__)

    app.config.from_object("config.Config")

    # Allow up to 6 MB for the complete multipart request.
    # The receipt utility separately enforces a 5 MB file limit.
    app.config["MAX_CONTENT_LENGTH"] = 6 * 1024 * 1024

    # Store receipts outside the public static directory.
    app.config["RECEIPT_FOLDER"] = os.path.join(
        app.instance_path,
        "receipts"
    )

    os.makedirs(app.config["RECEIPT_FOLDER"], exist_ok=True)

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)

    login_manager.login_view = "auth.login"

    # IST template filters
    app.jinja_env.filters["ist"] = to_ist

    app.jinja_env.filters["ist_format"] = (
        lambda value, fmt="%d-%m-%Y %I:%M %p":
        to_ist(value).strftime(fmt) if value else "—"
    )

    # Import blueprints
    from app.routes.auth import auth
    from app.routes.employee import employee
    from app.routes.approver import approver
    from app.routes.discussion import discussion
    from app.routes.finance import finance
    from app.routes.receipts import receipts

    # Register blueprints
    app.register_blueprint(auth)
    app.register_blueprint(employee)
    app.register_blueprint(approver)
    app.register_blueprint(discussion)
    app.register_blueprint(finance)
    app.register_blueprint(receipts)

    from app import models

    return app
