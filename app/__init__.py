import os

import click
from flask import Flask, abort, render_template, request
from sqlalchemy.exc import SQLAlchemyError

from .models import db
from .storage import attachment_request_limit


def create_app(test_config=None):
    """Create and configure the Flask application."""
    app = Flask(__name__)
    app.config.from_mapping(
        SQLALCHEMY_DATABASE_URI=os.environ.get("DATABASE_URL"),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        SQLALCHEMY_ENGINE_OPTIONS={"pool_pre_ping": True},
        S3_BUCKET_NAME=(os.environ.get("S3_BUCKET_NAME") or "").strip(),
        AWS_REGION=(os.environ.get("AWS_REGION") or "").strip(),
        S3_PRESIGN_EXPIRES_SECONDS=os.environ.get(
            "S3_PRESIGN_EXPIRES_SECONDS", "300"
        ),
        S3_MAX_UPLOAD_BYTES=os.environ.get("S3_MAX_UPLOAD_BYTES", "5242880"),
    )

    if test_config:
        app.config.update(test_config)

    app.config["MAX_CONTENT_LENGTH"] = attachment_request_limit(
        app.config.get("S3_MAX_UPLOAD_BYTES")
    )

    if not app.config.get("SQLALCHEMY_DATABASE_URI"):
        raise RuntimeError(
            "DATABASE_URL is not set. Copy .env.example, configure a PostgreSQL "
            "connection string, and export DATABASE_URL before starting the app."
        )

    db.init_app(app)

    from .routes import bp

    app.register_blueprint(bp)

    @app.before_request
    def enforce_request_body_limit():
        limit = attachment_request_limit(app.config.get("S3_MAX_UPLOAD_BYTES"))
        content_length = request.content_length
        if content_length is not None and content_length > limit:
            abort(413)

    @app.cli.command("init-db")
    def init_db():
        """Create the database tables."""
        db.create_all()
        click.echo("Created database tables.")

    @app.errorhandler(404)
    def not_found(error):
        return render_template("404.html"), 404

    @app.errorhandler(413)
    def request_too_large(error):
        return render_template("413.html"), 413

    @app.errorhandler(SQLAlchemyError)
    def database_error(error):
        db.session.rollback()
        app.logger.error("Unhandled database error", exc_info=error)
        return render_template("database_error.html"), 503

    return app
