import logging
import os
from datetime import timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_from_directory
from werkzeug.exceptions import HTTPException
from werkzeug.middleware.proxy_fix import ProxyFix

from api.common import ServiceError
from extensions import bcrypt, cors, db, jwt, migrate

FRONTEND_ROOT = Path(__file__).resolve().parents[1]
FRONTEND_ALLOWED_FILES = frozenset({
    "index.html",
    "styles.css",
    "mobile.css",
    "app.js",
    "api.js",
    "api-config.js",
})

_HTTP_ERROR_MESSAGES = {
    400: "Requisição inválida.",
    401: "Faça login para continuar.",
    403: "Acesso negado.",
    404: "Rota não encontrada.",
    405: "Método não permitido para esta rota.",
    413: "Corpo da requisição excede o limite permitido (64 KB).",
    415: "Content-Type não suportado. Use application/json.",
    429: "Muitas requisições em sequência. Aguarde alguns segundos.",
}


def _validate_secret(name: str, value: str | None, secure_mode: bool) -> str:
    cleaned = (value or "").strip()
    if not cleaned:
        raise ValueError(f"Variável obrigatória ausente: {name}.")
    if secure_mode and (len(cleaned) < 32 or "troque" in cleaned.lower()):
        raise ValueError(f"{name} insegura para produção: use ao menos 32 caracteres aleatórios.")
    return cleaned


def create_app():
    load_dotenv()
    app = Flask(__name__)

    proxy_hops = int(os.getenv("PROXY_FIX_HOPS", "1"))
    if proxy_hops > 0:
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=proxy_hops, x_proto=proxy_hops, x_host=proxy_hops)

    secure_cookies = os.getenv("JWT_COOKIE_SECURE", "True").lower() == "true"
    samesite = os.getenv("JWT_COOKIE_SAMESITE", "Lax")
    if samesite == "None" and not secure_cookies:
        raise ValueError("SameSite=None exige JWT_COOKIE_SECURE=True (HTTPS).")

    db_uri = (os.getenv("SQLALCHEMY_DATABASE_URI") or "").strip()
    if not db_uri:
        raise ValueError("Variável obrigatória ausente: SQLALCHEMY_DATABASE_URI.")

    tz_name = os.getenv("TIMEZONE", "America/Sao_Paulo")
    ZoneInfo(tz_name)  # falha cedo se o fuso configurado for inválido

    app.config["SECRET_KEY"] = _validate_secret("SECRET_KEY", os.getenv("SECRET_KEY"), secure_cookies)
    app.config["JWT_SECRET_KEY"] = _validate_secret("JWT_SECRET_KEY", os.getenv("JWT_SECRET_KEY"), secure_cookies)
    app.config["SQLALCHEMY_DATABASE_URI"] = db_uri
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["MAX_CONTENT_LENGTH"] = int(os.getenv("MAX_CONTENT_LENGTH", str(64 * 1024)))
    app.config["JWT_TOKEN_LOCATION"] = ["cookies"]
    app.config["JWT_COOKIE_CSRF_PROTECT"] = True
    app.config["JWT_COOKIE_SECURE"] = secure_cookies
    app.config["JWT_COOKIE_SAMESITE"] = samesite
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=int(os.getenv("JWT_EXPIRES_HOURS", "8")))
    app.config["TIMEZONE"] = tz_name
    app.config["GOOGLE_CLIENT_ID"] = os.getenv("GOOGLE_CLIENT_ID", "").strip()
    app.config["GENNERA_API_URL"] = os.getenv("GENNERA_API_URL", "").strip().rstrip("/")
    app.config["GENNERA_API_TOKEN"] = os.getenv("GENNERA_API_TOKEN", "").strip()
    app.config["GENNERA_INSTITUTION_ID"] = os.getenv("GENNERA_INSTITUTION_ID", "").strip()

    rate_limit_env = os.getenv("RATE_LIMIT_ENABLED")
    if rate_limit_env is not None:
        app.config["RATE_LIMIT_ENABLED"] = rate_limit_env.lower() == "true"

    # Pool enxuto e timeouts seguros para hardware restrito (ex.: JotaNode 952 MB RAM)
    engine_options: dict = {
        "pool_size": int(os.getenv("DB_POOL_SIZE", "4")),
        "max_overflow": int(os.getenv("DB_MAX_OVERFLOW", "2")),
        "pool_timeout": int(os.getenv("DB_POOL_TIMEOUT", "10")),
        "pool_recycle": int(os.getenv("DB_POOL_RECYCLE", "900")),
        "pool_pre_ping": os.getenv("DB_POOL_PRE_PING", "True").lower() == "true",
    }
    if db_uri.startswith("postgresql"):
        engine_options["connect_args"] = {
            "connect_timeout": 5,
            "options": "-c statement_timeout=10000 -c lock_timeout=5000 -c idle_in_transaction_session_timeout=15000",
        }
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = engine_options

    app.url_map.strict_slashes = False  # /api/offerings e /api/offerings/ funcionam
    app.json.sort_keys = False  # mantém a ordem dos campos como escrita no código

    # Integra logs da aplicação ao logger do Gunicorn quando rodando sob Gunicorn
    gunicorn_logger = logging.getLogger("gunicorn.error")
    if gunicorn_logger.handlers:
        app.logger.handlers = gunicorn_logger.handlers
        app.logger.setLevel(gunicorn_logger.level)

    db.init_app(app)
    jwt.init_app(app)
    bcrypt.init_app(app)
    migrate.init_app(app, db)

    origins = [o.strip().rstrip("/") for o in os.getenv("CORS_ORIGINS", "").split(",") if o.strip()]
    if "*" in origins:
        raise ValueError("CORS_ORIGINS não pode conter '*' com supports_credentials=True.")
    app.config["CORS_ORIGINS_LIST"] = origins
    cors.init_app(app, supports_credentials=True, origins=origins)

    import models  # noqa: F401  (registra as tabelas no metadata do SQLAlchemy)
    from api import api_bp

    app.register_blueprint(api_bp)

    if os.getenv("SERVE_FRONTEND", "False").lower() == "true":
        register_frontend_routes(app)

    register_security_headers(app)
    register_error_handlers(app)
    return app


def register_security_headers(app: Flask):
    @app.after_request
    def apply_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        if app.config.get("JWT_COOKIE_SECURE"):
            response.headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
        if request.path.startswith("/api/") and request.path != "/api/health":
            response.headers.setdefault("Cache-Control", "no-store")
        return response


def register_frontend_routes(app: Flask):
    if not (FRONTEND_ROOT / "index.html").is_file():
        app.logger.warning("SERVE_FRONTEND=True ignorado: index.html não encontrado em %s", FRONTEND_ROOT)
        return

    @app.get("/")
    def serve_frontend_index():
        return send_from_directory(FRONTEND_ROOT, "index.html")

    @app.get("/<string:filename>")
    def serve_frontend_file(filename: str):
        if filename not in FRONTEND_ALLOWED_FILES:
            return _error("Rota não encontrada.", 404)
        return send_from_directory(FRONTEND_ROOT, filename)

    @app.get("/assets/<path:asset_path>")
    def serve_frontend_asset(asset_path: str):
        return send_from_directory(FRONTEND_ROOT / "assets", asset_path)


def _error(message: str, status: int, fields: dict | None = None, headers: dict | None = None):
    body: dict = {"error": message}
    if fields:
        body["fields"] = fields
    response = jsonify(body)
    if headers:
        for k, v in headers.items():
            response.headers[k] = v
    return response, status


def register_error_handlers(app: Flask):
    @app.errorhandler(ServiceError)
    def handle_service_error(err: ServiceError):
        return _error(err.message, err.status, err.fields, err.headers)

    # --- erros do JWT (token ausente, inválido, expirado, CSRF) ---
    @jwt.unauthorized_loader
    def missing_token(reason: str):
        # A extensão usa este mesmo callback para "sem cookie" e para falha de CSRF.
        # CSRF vira 403 (o front não deve tratar como "sessão expirada").
        if "CSRF" in reason:
            return _error(
                "Token CSRF ausente ou inválido. Envie o valor do cookie csrf_access_token "
                "no header X-CSRF-TOKEN.",
                403,
            )
        return _error("Faça login para continuar.", 401)

    @jwt.invalid_token_loader
    def invalid_token(reason: str):
        return _error("Sessão inválida. Faça login novamente.", 401)

    @jwt.expired_token_loader
    def expired_token(jwt_header, jwt_payload):
        return _error("Sua sessão expirou. Faça login novamente.", 401)

    # --- todos os erros HTTP (400, 404, 405, 413, 415, 429, etc.) sempre em JSON ---
    @app.errorhandler(HTTPException)
    def handle_http_exception(err: HTTPException):
        code = err.code or 500
        message = _HTTP_ERROR_MESSAGES.get(code, err.description or "Erro na requisição.")
        return _error(message, code)

    @app.errorhandler(500)
    def internal_error(_):
        db.session.rollback()
        return _error("Erro interno do servidor.", 500)


if __name__ == "__main__":
    create_app().run(
        host=os.getenv("FLASK_HOST", "127.0.0.1"),
        port=int(os.getenv("FLASK_PORT", "8000")),
        debug=os.getenv("FLASK_DEBUG", "False").lower() == "true",
    )
