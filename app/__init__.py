"""Фабрика приложения Flask."""
from __future__ import annotations

from flask import Flask

from .config import get_config
from .extensions import csrf, db, login_manager, migrate


def create_app(config_name: str | None = None) -> Flask:
    app = Flask(__name__, instance_relative_config=False)
    config_cls = get_config(config_name)
    app.config.from_object(config_cls)

    config_cls.UPLOAD_FOLDER_AVATARS.mkdir(parents=True, exist_ok=True)
    config_cls.UPLOAD_FOLDER_CSV.mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)

    from .models import user as _user_model  # noqa: F401
    from .models import threat as _threat_model  # noqa: F401
    from .models import tactic as _tactic_model  # noqa: F401
    from .models import measure as _measure_model  # noqa: F401

    from .blueprints.main import bp as main_bp
    from .blueprints.auth import bp as auth_bp
    from .blueprints.threats import bp as threats_bp
    from .blueprints.measures import bp as measures_bp
    from .blueprints.tactics import bp as tactics_bp
    from .blueprints.analytics import bp as analytics_bp
    from .blueprints.admin import bp as admin_bp
    from .blueprints.profile import bp as profile_bp
    from .blueprints.api import bp as api_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(threats_bp, url_prefix="/threats")
    app.register_blueprint(measures_bp, url_prefix="/measures")
    app.register_blueprint(tactics_bp, url_prefix="/tactics")
    app.register_blueprint(analytics_bp, url_prefix="/analytics")
    app.register_blueprint(admin_bp, url_prefix="/admin")
    app.register_blueprint(profile_bp, url_prefix="/profile")
    app.register_blueprint(api_bp, url_prefix="/api/v1")
    csrf.exempt(api_bp)

    from .cli import register_commands
    register_commands(app)

    @app.context_processor
    def inject_globals():
        from .models.threat import Threat
        from .models.measure import Measure
        from .models.tactic import Tactic
        return {
            "app_name": "Threat Analyzer",
            "nav_counts": {
                "threats": Threat.query.count() if _has_table("threats") else 0,
                "measures": Measure.query.count() if _has_table("measures") else 0,
                "tactics": Tactic.query.count() if _has_table("tactics") else 0,
            },
        }

    return app


def _has_table(name: str) -> bool:
    """Безопасно проверяем наличие таблицы (БД может быть ещё не инициализирована)."""
    try:
        from sqlalchemy import inspect
        return inspect(db.engine).has_table(name)
    except Exception:
        return False
