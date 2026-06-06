from flask import Flask

from .config import get_config
from .routes import bp as main_bp


def create_app(config_name: str | None = None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)

    app.config.from_object(get_config(config_name))

    @app.context_processor
    def inject_globals():
        return {
            "app_name": app.config.get("APP_NAME", "Lestari Flask"),
            "db_driver": app.config.get("DB_CONNECTION", "mysql"),
        }

    app.register_blueprint(main_bp)

    return app
