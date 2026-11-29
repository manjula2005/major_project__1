"""
Lightweight drop-in replacement for flask_jwt_extended using standard PyJWT.
"""
import datetime
from functools import wraps
from flask import request, jsonify, current_app, g
import jwt

class JWTManager:
    def __init__(self, app=None):
        self._unauthorized_callback = None
        self._invalid_token_callback = None
        self._expired_token_callback = None
        if app:
            self.init_app(app)

    def init_app(self, app):
        app.jwt_manager = self

    def unauthorized_loader(self, callback):
        self._unauthorized_callback = callback
        return callback

    def invalid_token_loader(self, callback):
        self._invalid_token_callback = callback
        return callback

    def expired_token_loader(self, callback):
        self._expired_token_callback = callback
        return callback


def create_access_token(identity, expires_delta=None):
    secret = current_app.config.get("JWT_SECRET_KEY") or current_app.config.get("SECRET_KEY", "secret-key")
    if expires_delta is None:
        expires_delta = current_app.config.get("JWT_ACCESS_TOKEN_EXPIRES", datetime.timedelta(days=7))
    if isinstance(expires_delta, (int, float)):
        expires_delta = datetime.timedelta(seconds=expires_delta)
        
    payload = {
        "sub": str(identity),
        "iat": datetime.datetime.now(datetime.timezone.utc),
        "exp": datetime.datetime.now(datetime.timezone.utc) + expires_delta
    }
    return jwt.encode(payload, secret, algorithm="HS256")


def verify_jwt_in_request():
    auth_header = request.headers.get("Authorization", "")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise ValueError("Missing or invalid Authorization header")
    token = auth_header.split(" ", 1)[1].strip()
    secret = current_app.config.get("JWT_SECRET_KEY") or current_app.config.get("SECRET_KEY", "secret-key")
    try:
        payload = jwt.decode(token, secret, algorithms=["HS256"])
        g.jwt_identity = payload.get("sub")
        return payload
    except jwt.ExpiredSignatureError:
        raise ValueError("Token expired")
    except Exception as e:
        raise ValueError(f"Invalid token: {e}")


def get_jwt_identity():
    if hasattr(g, "jwt_identity"):
        return g.jwt_identity
    try:
        verify_jwt_in_request()
        return g.jwt_identity
    except Exception:
        return None


def jwt_required(optional=False):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            try:
                verify_jwt_in_request()
            except ValueError as e:
                err_msg = str(e)
                if not optional:
                    mgr = getattr(current_app, "jwt_manager", None)
                    if "expired" in err_msg.lower() and mgr and mgr._expired_token_callback:
                        return mgr._expired_token_callback(None, None)
                    if "missing" in err_msg.lower() and mgr and mgr._unauthorized_callback:
                        return mgr._unauthorized_callback(err_msg)
                    if mgr and mgr._invalid_token_callback:
                        return mgr._invalid_token_callback(err_msg)
                    return jsonify({"error": err_msg}), 401
            return fn(*args, **kwargs)
        return wrapper
    return decorator
