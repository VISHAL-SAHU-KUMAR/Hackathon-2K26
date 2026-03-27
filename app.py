from flask import Flask, render_template

from config.config import Config
from database.db import db
from database.seed import seed_demo_data
from routes.ai_routes import ai_bp
from routes.auth_routes import auth_bp
from routes.caregiver_routes import caregiver_bp
from routes.patient_routes import patient_bp


def create_app() -> Flask:
    """Application factory used for local runs and testing."""

    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(patient_bp)
    app.register_blueprint(caregiver_bp)
    app.register_blueprint(ai_bp)

    @app.get("/")
    def index():
        """Render the landing page."""

        return render_template("index.html", app_name=Config.APP_NAME)

    @app.get("/login")
    def login_page():
        """Render the demo login page."""

        return render_template("login.html", app_name=Config.APP_NAME)

    @app.get("/dashboard")
    def dashboard_page():
        """Render the caregiver dashboard page."""

        return render_template("dashboard.html", app_name=Config.APP_NAME)

    @app.get("/elderly-app")
    def elderly_app_page():
        """Render the large-button elderly user page."""

        return render_template("elderly_app.html", app_name=Config.APP_NAME)

    with app.app_context():
        db.create_all()
        seed_demo_data()

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
