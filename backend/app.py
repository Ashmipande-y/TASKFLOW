"""
Application Factory
===================
Creates and configures the Flask app.
Using the factory pattern makes it easy to spin up
different configs for testing vs. production.
"""

import logging
import os
from flask import Flask, jsonify
from flask_cors import CORS
from extensions import db


def create_app(config: dict | None = None) -> Flask:
    app = Flask(__name__)

    # ── Configuration ────────────────────────────────────────────────────────
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
        "DATABASE_URL", "sqlite:///taskflow.db"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    if config:
        app.config.update(config)

    # ── Extensions ───────────────────────────────────────────────────────────
    CORS(app, origins=[
        "http://localhost:5173",
        "http://localhost:3000",
        os.getenv("FRONTEND_URL", "*")
    ])
    db.init_app(app)

    # ── Routes ───────────────────────────────────────────────────────────────
    from routes.task_routes import tasks_bp
    app.register_blueprint(tasks_bp)

    # ── Health check ─────────────────────────────────────────────────────────
    @app.route("/api/health")
    def health():
        return jsonify({"status": "ok"}), 200

    # ── Global error handlers ────────────────────────────────────────────────
    @app.errorhandler(404)
    def not_found(_):
        return jsonify({"error": "NOT_FOUND", "message": "Resource not found."}), 404

    @app.errorhandler(405)
    def method_not_allowed(_):
        return jsonify({"error": "METHOD_NOT_ALLOWED", "message": "Method not allowed."}), 405

    @app.errorhandler(500)
    def internal_error(exc):
        app.logger.exception("Unhandled exception: %s", exc)
        return jsonify({"error": "INTERNAL_ERROR", "message": "An unexpected error occurred."}), 500

    # ── DB init ──────────────────────────────────────────────────────────────
    with app.app_context():
        import models  # noqa: F401 — registers models with SQLAlchemy
        db.create_all()

    # ── Logging ──────────────────────────────────────────────────────────────
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    return app
