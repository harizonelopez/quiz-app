from flask_login import LoginManager
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect

# Database
db = SQLAlchemy()

# Database migrations
migrate = Migrate()

# Authentication
login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.login_message = "Sign in to access this page."
login_manager.login_message_category = "info"

# CSRF protection
csrf = CSRFProtect()
