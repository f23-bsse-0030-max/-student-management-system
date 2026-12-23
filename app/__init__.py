import os

from flask import Flask

from app.database import init_db
from app.routes import main


def create_app(test_config=None):
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    app = Flask(
        __name__,
        template_folder=os.path.join(project_root, "templates")
    )

    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "development-key"),
        DATABASE=os.path.join(app.instance_path, "students.db"),
        DATABASE_URL=os.environ.get("DATABASE_URL")
    )

    if test_config:
        app.config.update(test_config)

    os.makedirs(app.instance_path, exist_ok=True)

    with app.app_context():
        init_db()

    app.register_blueprint(main)
    return app
