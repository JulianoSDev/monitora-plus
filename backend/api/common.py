"""Peças compartilhadas pelos módulos da API (sem dependência de nenhum deles)."""

import math
import re
import threading
import time
from collections import deque
from datetime import datetime
from functools import wraps
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

from flask import current_app, request
from werkzeug.exceptions import BadRequest

from extensions import db

# Faixas de 40 minutos permitidas (as mesmas do front).
TIME_BANDS = ["14:00 - 14:40", "15:00 - 15:40", "16:30 - 17:10", "18:30 - 19:10"]
SLOT_DURATION_MINUTES = 40

WEEKDAY_NAMES = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]

_CONTROL_CHARS_RE = re.compile(r"[\x00-\x1f\x7f]")


class ServiceError(Exception):
    """Erro de regra de negócio/validação. A rota o converte em resposta JSON."""

    def __init__(
        self,
        message: str,
        status: int = 400,
        fields: dict | None = None,
        headers: dict | None = None,
    ):
        super().__init__(message)
        self.message = message
        self.status = status
        self.fields = fields or {}
        self.headers = headers or {}


def clean_text(value) -> str:
    """Normaliza entrada textual removendo NUL bytes e caracteres de controle."""
    if isinstance(value, str):
        # Substitui quebras de linha por espaço e descarta NUL / controles ASCII
        normalized = value.replace("\r", " ").replace("\n", " ").replace("\t", " ")
        normalized = _CONTROL_CHARS_RE.sub("", normalized)
        return normalized.strip()
    if isinstance(value, int) and not isinstance(value, bool):
        return str(value)
    return ""


def get_json_body() -> dict:
    """Retorna o corpo JSON como dict, exigindo Content-Type application/json quando há corpo."""
    raw = request.get_data(cache=True)
    if not raw or not raw.strip():
        return {}
    if not request.is_json:
        raise ServiceError("Content-Type deve ser application/json.", 415)
    try:
        data = request.get_json(force=False, silent=False)
    except BadRequest as err:
        raise ServiceError("Corpo JSON malformado.", 400) from err
    if not isinstance(data, dict):
        raise ServiceError("O corpo da requisição deve ser um objeto JSON.", 400)
    return data


def parse_pagination(default_limit: int = 200, max_limit: int = 200, max_offset: int = 100_000) -> tuple[int, int]:
    """Lê ?limit=&offset= opcionais mantendo retrocompatibilidade e tetos seguros."""
    raw_limit = request.args.get("limit")
    raw_offset = request.args.get("offset")
    limit = default_limit
    offset = 0
    if raw_limit is not None and raw_limit != "":
        if not (raw_limit.isascii() and raw_limit.isdigit()):
            raise ServiceError("Parâmetro 'limit' inválido.", 422, {"limit": "Informe um inteiro positivo."})
        limit = max(1, min(int(raw_limit), max_limit))
    if raw_offset is not None and raw_offset != "":
        if not (raw_offset.isascii() and raw_offset.isdigit()):
            raise ServiceError("Parâmetro 'offset' inválido.", 422, {"offset": "Informe um inteiro >= 0."})
        offset = int(raw_offset)
        if offset > max_offset:
            raise ServiceError(
                f"Parâmetro 'offset' excede o máximo permitido ({max_offset}).",
                422,
                {"offset": f"Informe um valor até {max_offset}."},
            )
    return limit, offset


def check_auth_origin() -> None:
    """Defesa contra Login CSRF: quando o navegador envia Origin, ela deve ser autorizada."""
    origin = (request.headers.get("Origin") or "").strip().rstrip("/")
    if not origin:
        return
    allowed = set(current_app.config.get("CORS_ORIGINS_LIST") or [])
    host_parsed = urlparse(request.host_url)
    same_origin = f"{host_parsed.scheme}://{host_parsed.netloc}".rstrip("/")
    allowed.add(same_origin)
    if origin not in allowed:
        raise ServiceError("Origem da requisição não autorizada.", 403)


class _RateLimiter:
    """Rate limiter in-memory por janela deslizante (thread-safe, sem dependências extras)."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._buckets: dict[str, deque[float]] = {}

    def reset(self) -> None:
        with self._lock:
            self._buckets.clear()

    def check(self, key: str, max_requests: int, window_seconds: int) -> tuple[bool, int]:
        now = time.monotonic()
        cutoff = now - window_seconds
        with self._lock:
            bucket = self._buckets.get(key)
            if bucket is None:
                bucket = deque()
                self._buckets[key] = bucket
            while bucket and bucket[0] <= cutoff:
                bucket.popleft()
            if len(bucket) >= max_requests:
                retry_after = max(1, math.ceil(window_seconds - (now - bucket[0])))
                return False, retry_after
            bucket.append(now)
            # Evita crescimento indefinido de chaves em RAM reduzida (TV Box), mesmo sob flood
            if len(self._buckets) > 2048:
                stale = [k for k, q in self._buckets.items() if not q or q[-1] <= cutoff]
                for k in stale:
                    del self._buckets[k]
                if len(self._buckets) > 4096:
                    oldest = sorted(self._buckets.items(), key=lambda item: item[1][-1] if item[1] else 0.0)
                    for k, _ in oldest[: len(self._buckets) - 2048]:
                        del self._buckets[k]
        return True, 0


_rate_limiter = _RateLimiter()


def reset_rate_limiter() -> None:
    _rate_limiter.reset()


def check_rate_limit(scope: str, max_requests: int, window_seconds: int, key_suffix: str = "") -> None:
    """Aplica limite de requisições por IP (e sufixo opcional) retornando HTTP 429 em JSON."""
    enabled = current_app.config.get("RATE_LIMIT_ENABLED")
    if enabled is None:
        enabled = not current_app.testing
    if not enabled:
        return
    ip = (request.remote_addr or "unknown").strip()
    bucket_key = f"{scope}:{ip}:{key_suffix}" if key_suffix else f"{scope}:{ip}"
    allowed, retry_after = _rate_limiter.check(bucket_key, max_requests, window_seconds)
    if not allowed:
        raise ServiceError(
            "Muitas tentativas em sequência. Aguarde alguns segundos e tente novamente.",
            429,
            headers={"Retry-After": str(retry_after)},
        )


def now_local() -> datetime:
    """Data/hora atual no fuso configurado, sem tzinfo (compatível com date + time do banco)."""
    tz = ZoneInfo(current_app.config["TIMEZONE"])
    return datetime.now(tz).replace(tzinfo=None)


def transactional(fn):
    """Faz commit se o método terminar bem e rollback se qualquer exceção sair dele."""

    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            result = fn(*args, **kwargs)
            db.session.commit()
            return result
        except Exception:
            db.session.rollback()
            raise

    return wrapper
