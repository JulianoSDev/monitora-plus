import re
import secrets
import threading
import time

import requests
from flask import current_app
from flask_jwt_extended import create_access_token
from google.auth import exceptions as google_exceptions
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token as google_id_token
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from api.common import ServiceError, clean_text, transactional
from api.offerings.services import OfferingService
from extensions import bcrypt, db

EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
RA_RE = re.compile(r"^\d{5,12}$")

MIN_PASSWORD_LENGTH = 8  # alinhado ao frontend e NIST SP 800-63B
MAX_PASSWORD_BYTES = 72  # limite do bcrypt
GOOGLE_ONBOARDING_SALT = "monitora-google-onboarding-v1"
GOOGLE_ONBOARDING_MAX_AGE = 600  # 10 minutos

USER_COLUMNS = "id, role, name, ra, email, course, offering_id, avatar_url, (google_sub IS NOT NULL) AS has_google"

_dummy_hash: str | None = None
_dummy_hash_lock = threading.Lock()


class _CachedGoogleRequest(google_requests.Request):
    """Transport thread-safe com sessão por thread e cache em memória dos certs do Google."""

    def __init__(self) -> None:
        self._local = threading.local()
        self._lock = threading.Lock()
        self._fetch_lock = threading.Lock()
        self._cache: dict[str, tuple[float, float, object]] = {}
        super().__init__(session=None)

    @property
    def session(self) -> requests.Session:
        sess = getattr(self._local, "session", None)
        if sess is None:
            sess = requests.Session()
            self._local.session = sess
        return sess

    @session.setter
    def session(self, value) -> None:
        if value is not None:
            self._local.session = value

    def clear_cache(self, min_age_seconds: float = 60.0) -> bool:
        """Limpa cache somente se a entrada tiver ao menos min_age_seconds (anti-cache-busting)."""
        now = time.monotonic()
        cleared = False
        with self._lock:
            for url in list(self._cache.keys()):
                fetched_at = self._cache[url][1]
                if now - fetched_at >= min_age_seconds:
                    del self._cache[url]
                    cleared = True
        return cleared

    def __call__(self, url, method="GET", body=None, headers=None, timeout=8, **kwargs):
        cacheable = method.upper() == "GET" and "googleapis.com/oauth2/" in url
        now = time.monotonic()
        if cacheable:
            with self._lock:
                entry = self._cache.get(url)
                if entry and entry[0] > now:
                    return entry[2]

        with self._fetch_lock:
            if cacheable:
                now = time.monotonic()
                with self._lock:
                    entry = self._cache.get(url)
                    if entry and entry[0] > now:
                        return entry[2]

            response = super().__call__(
                url,
                method=method,
                body=body,
                headers=headers,
                timeout=timeout or 8,
                **kwargs,
            )
            if cacheable and getattr(response, "status", None) == 200:
                _ = response.data
                ttl = 1800.0
                cc = (response.headers or {}).get("cache-control", "")
                m = re.search(r"max-age=(\d+)", cc)
                if m:
                    ttl = max(300.0, min(float(int(m.group(1))), 3600.0))
                fetched_at = time.monotonic()
                with self._lock:
                    self._cache[url] = (fetched_at + ttl, fetched_at, response)
            return response


_google_request = _CachedGoogleRequest()


def _password_ok_length(password) -> bool:
    return isinstance(password, str) and len(password.encode("utf-8")) <= MAX_PASSWORD_BYTES


def _onboarding_serializer() -> URLSafeTimedSerializer:
    secret = current_app.config.get("SECRET_KEY") or current_app.config.get("JWT_SECRET_KEY")
    if not secret:
        raise ServiceError("Configuração de segurança incompleta no servidor.", 500)
    return URLSafeTimedSerializer(secret, salt=GOOGLE_ONBOARDING_SALT)


def _sanitize_avatar_url(value) -> str | None:
    if not isinstance(value, str):
        return None
    cleaned = value.strip()
    if not cleaned or len(cleaned) > 500:
        return None
    if not cleaned.startswith("https://"):
        return None
    return cleaned


def _get_dummy_hash() -> str:
    global _dummy_hash
    if _dummy_hash is None:
        with _dummy_hash_lock:
            if _dummy_hash is None:
                _dummy_hash = bcrypt.generate_password_hash("dummy-password").decode("utf-8")
    return _dummy_hash


class AuthService:
    @staticmethod
    def get_user(user_id: int) -> dict | None:
        row = db.session.execute(
            text(f"SELECT {USER_COLUMNS} FROM users WHERE id = :id"), {"id": user_id}
        ).mappings().first()
        return dict(row) if row else None

    @staticmethod
    def get_user_for_auth(user_id: int) -> dict | None:
        row = db.session.execute(
            text(f"SELECT {USER_COLUMNS}, token_version FROM users WHERE id = :id"),
            {"id": user_id},
        ).mappings().first()
        return dict(row) if row else None

    @staticmethod
    def issue_token(user_id: int, token_version: int = 0) -> str:
        return create_access_token(identity=str(user_id), additional_claims={"tv": token_version})

    @staticmethod
    @transactional
    def revoke_tokens(user_id: int) -> None:
        """Incrementa token_version para revogar imediatamente todos os JWTs ativos do usuário."""
        db.session.execute(
            text("UPDATE users SET token_version = token_version + 1 WHERE id = :id"),
            {"id": user_id},
        )

    @staticmethod
    @transactional
    def register(data: dict) -> tuple[dict, str]:
        role = data.get("role")
        name = " ".join(clean_text(data.get("name")).split())
        ra = clean_text(data.get("ra"))
        email = clean_text(data.get("email")).lower()
        password = data.get("password")
        course_raw = data.get("course")
        course = " ".join(course_raw.split()) if isinstance(course_raw, str) else ""
        offering_id = clean_text(data.get("offering_id"))
        professor_code = clean_text(data.get("professor_code")).upper()

        errors: dict[str, str] = {}

        if role not in ("student", "monitor"):
            errors["role"] = "Perfil inválido. Use 'student' ou 'monitor'."
        if len(name) < 3:
            errors["name"] = "Informe seu nome completo (mínimo 3 caracteres)."
        elif len(name) > 70:
            errors["name"] = "O nome pode ter no máximo 70 caracteres."
        if not RA_RE.match(ra):
            errors["ra"] = "A matrícula deve conter de 5 a 12 números."
        if not EMAIL_RE.match(email) or len(email) > 120:
            errors["email"] = "Informe um e-mail válido."
        if not isinstance(password, str) or len(password) < MIN_PASSWORD_LENGTH:
            errors["password"] = f"A senha deve ter no mínimo {MIN_PASSWORD_LENGTH} caracteres."
        elif not _password_ok_length(password):
            errors["password"] = "A senha é longa demais (máximo de 72 bytes)."

        offering = None
        if role == "student":
            if not course or len(course) > 80 or any(ord(c) < 32 for c in course):
                errors["course"] = "Informe uma turma válida com até 80 caracteres."
        elif role == "monitor":
            offering = db.session.execute(
                text("SELECT id, professor_code_hash FROM offerings WHERE id = :id"),
                {"id": offering_id},
            ).mappings().first()
            if not offering:
                errors["offering_id"] = "Selecione uma disciplina válida."
            if not professor_code:
                errors["professor_code"] = "Informe o código autorizado pelo professor."

        if errors:
            raise ServiceError("Dados inválidos. Corrija os campos destacados.", 422, errors)

        # Duplicidade de matrícula/e-mail em 1 única consulta
        existing = db.session.execute(
            text("SELECT ra, email FROM users WHERE ra = :ra OR email = :e"),
            {"ra": ra, "e": email},
        ).mappings().all()
        taken: dict[str, str] = {}
        for row in existing:
            if row["ra"] == ra:
                taken["ra"] = "Já existe uma conta cadastrada com esta matrícula."
            if row["email"] == email:
                taken["email"] = "Já existe uma conta cadastrada com este e-mail."
        if taken:
            raise ServiceError("Matrícula ou e-mail já cadastrados.", 409, taken)

        # Libera conexão/transação de leitura antes das operações CPU-bound de bcrypt
        db.session.rollback()

        if role == "monitor" and not OfferingService.check_professor_code(
            offering["professor_code_hash"], professor_code
        ):
            raise ServiceError(
                "Código inválido para esta disciplina. Solicite o código ao professor.",
                403,
                {"professor_code": "Código inválido para esta disciplina."},
            )

        password_hash = bcrypt.generate_password_hash(password).decode("utf-8")
        try:
            row = db.session.execute(
                text(
                    f"""
                    INSERT INTO users (role, name, ra, email, password_hash, course, offering_id)
                    VALUES (:role, :name, :ra, :email, :ph, :course, :offering_id)
                    RETURNING {USER_COLUMNS}, token_version
                    """
                ),
                {
                    "role": role,
                    "name": name,
                    "ra": ra,
                    "email": email,
                    "ph": password_hash,
                    "course": course if role == "student" else None,
                    "offering_id": offering_id if role == "monitor" else None,
                },
            ).mappings().one()
        except IntegrityError as err:
            raise ServiceError(
                "Matrícula ou e-mail já cadastrados.",
                409,
                {"ra": "Já existe uma conta com esta matrícula ou e-mail."},
            ) from err

        user = dict(row)
        tv = user.pop("token_version", 0)
        return user, AuthService.issue_token(user["id"], tv)

    @staticmethod
    def login(data: dict) -> tuple[dict, str]:
        identifier = clean_text(data.get("identifier")).lower()
        password = data.get("password")

        errors: dict[str, str] = {}
        if not identifier:
            errors["identifier"] = "Informe sua matrícula ou e-mail."
        if not isinstance(password, str) or not password:
            errors["password"] = "Digite sua senha para continuar."
        if errors:
            raise ServiceError("Dados inválidos. Corrija os campos destacados.", 422, errors)

        row = db.session.execute(
            text(f"SELECT {USER_COLUMNS}, password_hash, token_version FROM users WHERE ra = :i OR email = :i"),
            {"i": identifier},
        ).mappings().first()
        # Libera a conexão PG imediatamente antes do bcrypt (~250ms em ARMv7l)
        db.session.rollback()

        dummy = _get_dummy_hash()
        valid = False
        if _password_ok_length(password):
            valid = bcrypt.check_password_hash(row["password_hash"] if row else dummy, password)

        if not row or not valid:
            raise ServiceError(
                "Matrícula/e-mail ou senha inválidos. Confira os dados e tente novamente.",
                401,
                {"password": "Matrícula/e-mail ou senha inválidos. Confira os dados e tente novamente."},
            )

        user = {k: v for k, v in dict(row).items() if k not in ("password_hash", "token_version")}
        return user, AuthService.issue_token(user["id"], row["token_version"])

    @staticmethod
    def get_providers_status() -> dict:
        google_client_id = (current_app.config.get("GOOGLE_CLIENT_ID") or "").strip()
        gennera_ready = all(
            (current_app.config.get(k) or "").strip()
            for k in ("GENNERA_API_URL", "GENNERA_API_TOKEN", "GENNERA_INSTITUTION_ID")
        )
        return {
            "google": {
                "enabled": bool(google_client_id),
                "client_id": google_client_id or None,
            },
            "gennera": {
                "enabled": gennera_ready,
            },
        }

    @staticmethod
    def verify_google_credential(credential: str) -> dict:
        client_id = (current_app.config.get("GOOGLE_CLIENT_ID") or "").strip()
        if not client_id:
            raise ServiceError(
                "Login com Google ainda não está configurado no servidor (GOOGLE_CLIENT_ID ausente).",
                503,
            )
        if not isinstance(credential, str) or not credential.strip():
            raise ServiceError("Token de autenticação do Google ausente.", 422, {"credential": "Token inválido."})

        try:
            payload = google_id_token.verify_oauth2_token(
                credential.strip(),
                _google_request,
                client_id,
                clock_skew_in_seconds=10,
            )
        except ValueError as exc:
            if ("Could not find cert" in str(exc) or "Certificate" in str(exc)) and _google_request.clear_cache():
                try:
                    payload = google_id_token.verify_oauth2_token(
                        credential.strip(),
                        _google_request,
                        client_id,
                        clock_skew_in_seconds=10,
                    )
                except Exception as retry_exc:
                    current_app.logger.warning(
                        "Google token verification failed after cert refresh: %s: %s",
                        type(retry_exc).__name__,
                        retry_exc,
                    )
                    raise ServiceError(
                        "Não foi possível validar sua conta Google. Tente entrar novamente.", 401
                    ) from retry_exc
            else:
                current_app.logger.warning("Google token verification failed: %s: %s", type(exc).__name__, exc)
                raise ServiceError(
                    "Não foi possível validar sua conta Google. Tente entrar novamente.", 401
                ) from exc
        except (google_exceptions.TransportError, requests.RequestException) as exc:
            current_app.logger.warning("Google certs transport error: %s: %s", type(exc).__name__, exc)
            raise ServiceError(
                "Não foi possível contatar o Google agora. Tente novamente em alguns segundos.", 503
            ) from exc
        except Exception as exc:
            current_app.logger.warning("Google token verification failed: %s: %s", type(exc).__name__, exc)
            raise ServiceError(
                "Não foi possível validar sua conta Google. Tente entrar novamente.", 401
            ) from exc

        iss = payload.get("iss")
        if iss not in ("accounts.google.com", "https://accounts.google.com"):
            raise ServiceError("Emissor do token Google inválido.", 401)
        if payload.get("email_verified") is not True:
            raise ServiceError("Sua conta Google precisa ter um e-mail verificado.", 401)

        sub = clean_text(payload.get("sub"))
        email = clean_text(payload.get("email")).lower()
        name = " ".join(clean_text(payload.get("name") or email.split("@")[0]).split())[:70]
        avatar_url = _sanitize_avatar_url(payload.get("picture"))
        if not sub or not EMAIL_RE.match(email):
            raise ServiceError("Dados da conta Google incompletos.", 401)

        return {"sub": sub, "email": email, "name": name, "avatar_url": avatar_url}

    @staticmethod
    @transactional
    def authenticate_google(data: dict) -> dict:
        profile = AuthService.verify_google_credential(data.get("credential"))

        # Prioriza correspondência exata por google_sub antes de e-mail
        row = db.session.execute(
            text(
                f"""
                SELECT {USER_COLUMNS}, google_sub, token_version
                FROM users
                WHERE google_sub = :sub OR email = :email
                ORDER BY (google_sub = :sub) DESC NULLS LAST
                LIMIT 1
                """
            ),
            {"sub": profile["sub"], "email": profile["email"]},
        ).mappings().first()

        if row:
            if not row["google_sub"]:
                # Proteção contra OAuth pre-hijacking: não vincula Google silenciosamente a conta
                # criada por senha cujo e-mail não foi verificado.
                raise ServiceError(
                    "Já existe uma conta cadastrada com este e-mail usando senha. "
                    "Entre com sua matrícula/e-mail e senha.",
                    409,
                )
            if row["google_sub"] != profile["sub"]:
                raise ServiceError("Este e-mail já está vinculado a outra conta Google.", 409)

            new_avatar = profile["avatar_url"] or row["avatar_url"]
            if new_avatar != row["avatar_url"]:
                try:
                    updated = db.session.execute(
                        text(
                            f"""
                            UPDATE users
                            SET avatar_url = :avatar
                            WHERE id = :id
                            RETURNING {USER_COLUMNS}, token_version
                            """
                        ),
                        {"avatar": new_avatar, "id": row["id"]},
                    ).mappings().one()
                    user = dict(updated)
                except IntegrityError as err:
                    raise ServiceError("Este e-mail já está vinculado a outra conta Google.", 409) from err
            else:
                user = {k: v for k, v in dict(row).items() if k != "google_sub"}

            tv = user.pop("token_version", 0)
            return {"needs_onboarding": False, "user": user, "token": AuthService.issue_token(user["id"], tv)}

        onboarding_token = _onboarding_serializer().dumps(profile)
        return {
            "needs_onboarding": True,
            "onboarding_token": onboarding_token,
            "profile": {
                "name": profile["name"],
                "email": profile["email"],
                "avatar_url": profile["avatar_url"],
            },
        }

    @staticmethod
    @transactional
    def complete_google_registration(data: dict) -> tuple[dict, str]:
        raw_token = data.get("onboarding_token")
        if not isinstance(raw_token, str) or not raw_token.strip():
            raise ServiceError("Sessão de cadastro Google ausente. Entre com Google novamente.", 401)

        try:
            profile = _onboarding_serializer().loads(raw_token.strip(), max_age=GOOGLE_ONBOARDING_MAX_AGE)
        except SignatureExpired as err:
            raise ServiceError(
                "Seu tempo para concluir o cadastro Google expirou. Clique em Google novamente.", 401
            ) from err
        except BadSignature as err:
            raise ServiceError("Token de cadastro Google inválido. Clique em Google novamente.", 401) from err

        sub = clean_text(profile.get("sub"))
        email = clean_text(profile.get("email")).lower()
        avatar_url = _sanitize_avatar_url(profile.get("avatar_url"))

        role = data.get("role")
        name = " ".join(clean_text(data.get("name") or profile.get("name")).split())
        ra = clean_text(data.get("ra"))
        course_raw = data.get("course")
        course = " ".join(course_raw.split()) if isinstance(course_raw, str) else ""
        offering_id = clean_text(data.get("offering_id"))
        professor_code = clean_text(data.get("professor_code")).upper()

        errors: dict[str, str] = {}
        if role not in ("student", "monitor"):
            errors["role"] = "Perfil inválido. Use 'student' ou 'monitor'."
        if len(name) < 3:
            errors["name"] = "Informe seu nome completo (mínimo 3 caracteres)."
        elif len(name) > 70:
            errors["name"] = "O nome pode ter no máximo 70 caracteres."
        if not RA_RE.match(ra):
            errors["ra"] = "A matrícula deve conter de 5 a 12 números."

        offering = None
        if role == "student":
            if not course or len(course) > 80 or any(ord(c) < 32 for c in course):
                errors["course"] = "Informe uma turma válida com até 80 caracteres."
        elif role == "monitor":
            offering = db.session.execute(
                text("SELECT id, professor_code_hash FROM offerings WHERE id = :id"),
                {"id": offering_id},
            ).mappings().first()
            if not offering:
                errors["offering_id"] = "Selecione uma disciplina válida."
            if not professor_code:
                errors["professor_code"] = "Informe o código autorizado pelo professor."

        if errors:
            raise ServiceError("Dados inválidos. Corrija os campos destacados.", 422, errors)

        existing = db.session.execute(
            text("SELECT ra, email, google_sub FROM users WHERE ra = :ra OR email = :e OR google_sub = :sub"),
            {"ra": ra, "e": email, "sub": sub},
        ).mappings().all()
        taken: dict[str, str] = {}
        for row in existing:
            if row["ra"] == ra:
                taken["ra"] = "Já existe uma conta cadastrada com esta matrícula."
            if row["email"] == email or row["google_sub"] == sub:
                taken["email"] = "Já existe uma conta vinculada a este e-mail Google. Volte e clique em Google para entrar."
        if taken:
            raise ServiceError("Matrícula ou conta Google já cadastradas.", 409, taken)

        db.session.rollback()

        if role == "monitor" and not OfferingService.check_professor_code(
            offering["professor_code_hash"], professor_code
        ):
            raise ServiceError(
                "Código inválido para esta disciplina. Solicite o código ao professor.",
                403,
                {"professor_code": "Código inválido para esta disciplina."},
            )

        random_secret = secrets.token_urlsafe(32)
        password_hash = bcrypt.generate_password_hash(random_secret).decode("utf-8")

        try:
            row = db.session.execute(
                text(
                    f"""
                    INSERT INTO users (role, name, ra, email, password_hash, course, offering_id, google_sub, avatar_url)
                    VALUES (:role, :name, :ra, :email, :ph, :course, :offering_id, :sub, :avatar)
                    RETURNING {USER_COLUMNS}, token_version
                    """
                ),
                {
                    "role": role,
                    "name": name,
                    "ra": ra,
                    "email": email,
                    "ph": password_hash,
                    "course": course if role == "student" else None,
                    "offering_id": offering_id if role == "monitor" else None,
                    "sub": sub,
                    "avatar": avatar_url,
                },
            ).mappings().one()
        except IntegrityError as err:
            raise ServiceError(
                "Matrícula ou conta Google já cadastradas.",
                409,
                {"ra": "Já existe uma conta com esta matrícula ou conta Google."},
            ) from err

        user = dict(row)
        tv = user.pop("token_version", 0)
        return user, AuthService.issue_token(user["id"], tv)

    @staticmethod
    def authenticate_gennera(_data: dict) -> tuple[dict, str]:
        api_url = (current_app.config.get("GENNERA_API_URL") or "").strip()
        api_token = (current_app.config.get("GENNERA_API_TOKEN") or "").strip()
        inst_id = (current_app.config.get("GENNERA_INSTITUTION_ID") or "").strip()
        if not (api_url and api_token and inst_id):
            raise ServiceError(
                "Integração institucional Gennera (UNIFSA) aguardando credenciais oficiais da TI (GENNERA_API_TOKEN).",
                503,
            )
        raise ServiceError(
            "Conector Gennera configurado, mas a validação SAML/Webservice da instituição ainda precisa ser homologada com a TI.",
            501,
        )

    @staticmethod
    @transactional
    def delete_account(user_id: int) -> None:
        # Agendamentos saem em cascata (FK ON DELETE CASCADE); horários publicados ficam (created_by = NULL).
        db.session.execute(text("DELETE FROM users WHERE id = :id"), {"id": user_id})
