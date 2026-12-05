import os
from flask import Flask
from config import config
from app.extensions import db, migrate, login_manager, csrf

def create_app(config_name=None):
    app = Flask(__name__)

    config_name = config_name or os.getenv("FLASK_CONFIG", "development")
    app.config.from_object(config.get(config_name, config["default"]))

    # Debug logs for the database
    print("DEPLOYMENT CONFIG:", config_name)
    print("DATABASE CONFIG:", app.config["SQLALCHEMY_DATABASE_URI"].split("://")[0])
    print("DATABASE URL PRESENT:", bool(os.getenv("DATABASE_URL")))

    if not app.config.get("SECRET_KEY"):
        raise RuntimeError("SECRET_KEY missing. Set it in the .env file.")

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)

    # Register database models
    from app.models import User

    # Flask-Login user loader
    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    # Register blueprints
    from app.routes.auth import auth
    from app.routes.main import main
    from app.routes.player import player
    from app.routes.quiz import quiz
    from app.routes.leaderboard import leaderboard
    from app.routes.admin import admin

    app.register_blueprint(auth)
    app.register_blueprint(main)
    app.register_blueprint(player)
    app.register_blueprint(quiz)
    app.register_blueprint(leaderboard)
    app.register_blueprint(admin)

    return app