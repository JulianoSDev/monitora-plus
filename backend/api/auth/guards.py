"""Decorators de autenticação/autorização usados pelas rotas de todos os módulos."""

from functools import wraps

from flask import g
from flask_jwt_extended import get_jwt, get_jwt_identity, verify_jwt_in_request

from api.common import ServiceError

from .services import AuthService


def _parse_jwt_user_id() -> int:
    try:
        return int(get_jwt_identity())
    except (TypeError, ValueError) as err:
        raise ServiceError("Sessão inválida. Faça login novamente.", 401) from err


def auth_required(fn):
    """Exige cookie JWT válido (e header X-CSRF-TOKEN nos métodos que alteram dados).

    Verifica existência da conta e versão de token (revogação server-side no logout).
    Deixa o usuário logado em `g.current_user` (dict).
    """

    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        user_id = _parse_jwt_user_id()
        user = AuthService.get_user_for_auth(user_id)
        if not user:
            raise ServiceError("Sessão inválida. Faça login novamente.", 401)
        token_tv = get_jwt().get("tv", 0)
        if token_tv != user.pop("token_version", 0):
            raise ServiceError("Sessão encerrada. Faça login novamente.", 401)
        g.current_user = user
        return fn(*args, **kwargs)

    return wrapper


def monitor_required(fn):
    @wraps(fn)
    @auth_required
    def wrapper(*args, **kwargs):
        if g.current_user["role"] != "monitor":
            raise ServiceError("Apenas monitores podem acessar este recurso.", 403)
        return fn(*args, **kwargs)

    return wrapper
