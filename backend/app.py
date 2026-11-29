import os
import sys
from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager

from config import Config
from database import init_db


def create_app(config_object=None):
    app = Flask(__name__)

    # ------------------------------------------------------------------ config
    if config_object is None:
        config_object = Config
    app.config["SECRET_KEY"] = config_object.SECRET_KEY
    app.config["JWT_SECRET_KEY"] = config_object.JWT_SECRET_KEY
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = config_object.JWT_ACCESS_TOKEN_EXPIRES
    app.config["DEBUG"] = getattr(config_object, "DEBUG", False)

    # ------------------------------------------------------------------ CORS
    CORS(app, resources={r"/api/*": {"origins": config_object.CORS_ORIGINS}},
         supports_credentials=True)

    # ------------------------------------------------------------------ JWT
    jwt = JWTManager(app)

    @jwt.unauthorized_loader
    def missing_token_callback(reason):
        return {"error": "Authorization token missing", "detail": reason}, 401

    @jwt.invalid_token_loader
    def invalid_token_callback(reason):
        return {"error": "Invalid token", "detail": reason}, 401

    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_data):
        return {"error": "Token expired"}, 401

    # ------------------------------------------------------------------ DB
    init_db()

    # ------------------------------------------------------------------ blueprints
    from routes.auth import auth_bp
    from routes.products import products_bp
    from routes.pricing import pricing_bp
    from routes.analytics import analytics_bp
    from routes.competitors import competitors_bp
    from routes.reports import reports_bp

    for bp in (auth_bp, products_bp, pricing_bp, analytics_bp, competitors_bp, reports_bp):
        app.register_blueprint(bp)

    # ------------------------------------------------------------------ health
    @app.route("/api/health")
    def health():
        return {"status": "ok", "version": "1.0.0"}, 200

    # ------------------------------------------------------------------ UI Server
    from flask import send_from_directory

    @app.route("/", defaults={"path": ""})
    @app.route("/<path:path>")
    def serve_frontend(path):
        if path.startswith("api/"):
            return {"error": "Endpoint not found"}, 404
        static_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
        target_file = os.path.join(static_dir, path)
        if path and os.path.exists(target_file):
            return send_from_directory(static_dir, path)
        return send_from_directory(static_dir, "index.html")

    return app


if __name__ == "__main__":
    application = create_app()
    application.run(host="0.0.0.0", port=5000, debug=True)
