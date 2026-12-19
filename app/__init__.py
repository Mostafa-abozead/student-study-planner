
import os
import hashlib
import secrets
from datetime import datetime, timedelta, timezone

import click
from flask import Flask, render_template, request
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from werkzeug.middleware.proxy_fix import ProxyFix
from sqlalchemy import URL, inspect, text
from sqlalchemy.exc import SQLAlchemyError

from .models import MCPAccessToken, User, db
from .rate_limit import consume_rate_limit
from .storage import attachment_request_limit


def create_app(test_config=None):
    """Create and configure the Flask application."""

    app = Flask(__name__)

    if os.environ.get("TRUST_PROXY", "false").lower() == "true":
        app.wsgi_app = ProxyFix(
            app.wsgi_app,
            x_for=1,
            x_proto=1,
            x_host=1,
            x_port=1,
        )

    database_url = os.environ.get("DATABASE_URL")

    if not database_url and os.environ.get("APP_DB_PASSWORD"):
        database_url = URL.create(
            drivername="postgresql+psycopg",
            username=os.environ.get("APP_DB_USER"),
            password=os.environ.get("APP_DB_PASSWORD"),
            host=os.environ.get("APP_DB_HOST", "db"),
            port=int(os.environ.get("APP_DB_PORT", "5432")),
            database=os.environ.get("APP_DB_NAME"),
        )

    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY"),

        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=(
            os.environ.get(
                "SESSION_COOKIE_SECURE", "false"
            ).lower() == "true"
        ),

        SQLALCHEMY_DATABASE_URI=database_url,
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        SQLALCHEMY_ENGINE_OPTIONS={
            "pool_pre_ping": True
        },

        S3_BUCKET_NAME=(
            os.environ.get("S3_BUCKET_NAME") or ""
        ).strip(),

        AWS_REGION=(
            os.environ.get("AWS_REGION") or ""
        ).strip(),

        S3_PRESIGN_EXPIRES_SECONDS=os.environ.get(
            "S3_PRESIGN_EXPIRES_SECONDS", "300"
        ),

        S3_MAX_UPLOAD_BYTES=os.environ.get(
            "S3_MAX_UPLOAD_BYTES", "5242880"
        ),
    )

    if test_config is not None:
        app.config.update(test_config)

    if not app.config.get("SECRET_KEY"):
        raise RuntimeError(
            "SECRET_KEY is not set. Configure a long random secret in .env."
        )

    if not app.config.get("SQLALCHEMY_DATABASE_URI"):
        raise RuntimeError("Database configuration is missing.")

    app.config["MAX_CONTENT_LENGTH"] = attachment_request_limit(
        app.config.get("S3_MAX_UPLOAD_BYTES")
    )

    db.init_app(app)

    @app.before_request
    def set_request_upload_limit():
        request.max_content_length = attachment_request_limit(
            app.config.get("S3_MAX_UPLOAD_BYTES")
        )


    @app.before_request
    def enforce_shared_rate_limits():
        endpoint = request.endpoint
        if request.method != "POST":
            return None

        if endpoint in {"auth.login", "auth.signup"}:
            scope = "login" if endpoint == "auth.login" else "signup"
            limit, window = (10, 900) if scope == "login" else (5, 3600)
            identity = request.remote_addr or "unknown"
            if not consume_rate_limit(scope, identity, limit, window):
                return ("Too many attempts. Please try again later.", 429)

        if endpoint == "tasks.assistant_chat":
            user_id = getattr(request, "_rate_limit_user_id", None)
            if user_id is None:
                from flask_login import current_user
                if not current_user.is_authenticated:
                    return ("Authentication required.", 401)
                user_id = current_user.id
            if not consume_rate_limit("assistant-minute", user_id, 10, 60):
                from flask import jsonify
                return jsonify(error="Too many AI requests. Please wait a minute."), 429
            if not consume_rate_limit("assistant-daily", user_id, 100, 86400):
                from flask import jsonify
                return jsonify(error="Daily AI request limit reached. Try again tomorrow."), 429
        return None

    @app.cli.command("init-db")
    def init_db_command():
        """Create tables and safely upgrade the existing schema."""

        db.create_all()

        inspector = inspect(db.engine)

        if inspector.has_table("tasks"):
            columns = {
                column["name"]
                for column in inspector.get_columns("tasks")
            }

            if "user_id" not in columns:
                with db.engine.begin() as connection:
                    connection.execute(
                        text(
                            "ALTER TABLE tasks "
                            "ADD COLUMN user_id INTEGER "
                            "REFERENCES users(id) ON DELETE CASCADE"
                        )
                    )

                click.echo(
                    "Added tasks.user_id; "
                    "legacy tasks remain unassigned."
                )

        click.echo("Created/updated database tables.")

    @app.cli.command("create-mcp-token")
    @click.option("--email", required=True, help="Existing student account email.")
    @click.option("--name", default="AI Agent", show_default=True)
    @click.option("--expires-in-days", type=click.IntRange(1, 365), default=90)
    def create_mcp_token_command(email, name, expires_in_days):
        """Create a revocable MCP token and display the secret once."""
        user = db.session.execute(
            db.select(User).where(User.email == email.strip().lower())
        ).scalar_one_or_none()
        if user is None:
            raise click.ClickException("No student account exists for that email.")
        raw_token = secrets.token_urlsafe(32)
        token = MCPAccessToken(
            user_id=user.id,
            token_hash=hashlib.sha256(raw_token.encode("utf-8")).hexdigest(),
            name=name.strip()[:80] or "AI Agent",
            expires_at=datetime.now(timezone.utc) + timedelta(days=expires_in_days),
        )
        db.session.add(token)
        db.session.commit()
        click.echo("Copy this token now; it will not be shown again:")
        click.echo(raw_token)
        click.echo(f"Expires in {expires_in_days} days. Token record ID: {token.id}")

    @app.cli.command("revoke-mcp-token")
    @click.option("--token-id", type=click.IntRange(1), required=True)
    def revoke_mcp_token_command(token_id):
        """Revoke an existing MCP token by its database record ID."""
        token = db.session.get(MCPAccessToken, token_id)
        if token is None:
            raise click.ClickException("MCP token record was not found.")
        if token.revoked_at is None:
            token.revoked_at = datetime.now(timezone.utc)
            db.session.commit()
        click.echo(f"Revoked MCP token record {token_id}.")

    CSRFProtect(app)

    login_manager = LoginManager()
    login_manager.login_view = "auth.login"
    login_manager.login_message = (
        "Please log in to access your study planner."
    )
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        try:
            return db.session.get(User, int(user_id))
        except (TypeError, ValueError):
            return None

    from .auth import auth_bp
    from .routes import bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(bp)

    @app.errorhandler(SQLAlchemyError)
    def handle_database_error(error):
        db.session.rollback()
        app.logger.exception("Database operation failed")

        return (
            "Could not complete the request. Please try again later.",
            503,
        )

    @app.errorhandler(404)
    def handle_not_found(error):
        return render_template("404.html"), 404

    @app.errorhandler(413)
    def handle_request_too_large(error):
        return render_template("413.html"), 413

    if not app.testing:
        with app.app_context():
            try:
                inspector = inspect(db.engine)

                if not inspector.has_table("users"):
                    db.create_all()
                    app.logger.info("Created database tables.")

            except SQLAlchemyError:
                db.session.rollback()
                app.logger.exception(
                    "Database initialization check failed."
                )

    return app
