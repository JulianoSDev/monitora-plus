"""Suíte abrangente de segurança, concorrência, regressão e property-based testing (RC 1.0).

Executa EXCLUSIVAMENTE contra banco PostgreSQL descartável (MONITORA_TEST_DATABASE=1).
Testes do Google OAuth aqui são simulados (mock) e separados da validação real.
"""

import json
import os
from concurrent.futures import ThreadPoolExecutor
from datetime import date, time, timedelta
from threading import Barrier
from unittest.mock import patch

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from requests import RequestException
from sqlalchemy import text

from api.auth.services import _sanitize_avatar_url
from api.common import clean_text, reset_rate_limiter
from api.prefs.services import _validate_preferences
from app_factory import create_app
from extensions import db

pytestmark = pytest.mark.skipif(
    os.getenv("MONITORA_TEST_DATABASE") != "1",
    reason="Disposable test DB required (MONITORA_TEST_DATABASE=1)",
)

BASE_URL = "https://localhost"


@pytest.fixture(scope="module")
def app():
    application = create_app()
    application.testing = True
    return application


@pytest.fixture(autouse=True)
def clean_db(app):
    reset_rate_limiter()
    with app.app_context():
        db.session.execute(text("TRUNCATE bookings, slots, users RESTART IDENTITY CASCADE"))
        db.session.commit()
    yield
    reset_rate_limiter()


@pytest.fixture()
def codes():
    return json.loads(os.environ["PROFESSOR_CODES_JSON"])


_seq = 500000


def _register(app, codes, role="student", **extra):
    global _seq
    _seq += 1
    client = app.test_client()
    body = {
        "role": role,
        "name": f"Usuário Teste {_seq}",
        "ra": str(_seq),
        "email": f"u{_seq}@example.org",
        "password": "senha-forte-1234",
    }
    if role == "student":
        body["course"] = "ES1A"
    body.update(extra)
    if role == "monitor" and "professor_code" not in body:
        body["professor_code"] = codes[body["offering_id"]]
    resp = client.post("/api/auth/register", json=body, base_url=BASE_URL)
    assert resp.status_code == 201, resp.get_json()
    return client, resp.get_json()["csrf_token"], resp.get_json()["user"], body


def _publish_slot(client, csrf, codes, offering_id="off-ihc", days_ahead=10, band="14:00 - 14:40", capacity=3):
    day = (date.today() + timedelta(days=days_ahead)).isoformat()
    resp = client.post(
        "/api/slots",
        json={"date": day, "time": band, "capacity": capacity, "professor_code": codes[offering_id]},
        headers={"X-CSRF-TOKEN": csrf},
        base_url=BASE_URL,
    )
    assert resp.status_code == 201, resp.get_json()
    return resp.get_json()["slot"]


# ==================== 1. SEGURANÇA: LOGIN CSRF, HEADERS, PAYLOAD, JSON ERRORS ====================


def test_login_csrf_rejects_non_json_and_foreign_origin(app, codes):
    _, _, _, creds = _register(app, codes, role="student")
    attacker = app.test_client()

    # Content-Type text/plain (CORS simple request) deve ser bloqueado com 415 JSON
    r_plain = attacker.post(
        "/api/auth/login",
        data=json.dumps({"identifier": creds["ra"], "password": creds["password"]}),
        content_type="text/plain",
        base_url=BASE_URL,
    )
    assert r_plain.status_code == 415
    assert r_plain.is_json

    # JSON malformado deve retornar 400 JSON (nunca HTML)
    r_bad = attacker.post(
        "/api/auth/login",
        data="{invalido",
        content_type="application/json",
        base_url=BASE_URL,
    )
    assert r_bad.status_code == 400
    assert r_bad.is_json

    # Origin não autorizada em POST /auth/* deve retornar 403 JSON
    r_origin = attacker.post(
        "/api/auth/login",
        json={"identifier": creds["ra"], "password": creds["password"]},
        headers={"Origin": "https://evil.example"},
        base_url=BASE_URL,
    )
    assert r_origin.status_code == 403
    assert r_origin.is_json


def test_http_errors_and_payload_limit_always_return_json(app):
    client = app.test_client()

    # 413 Payload Too Large (> 64 KB)
    oversized = json.dumps({"identifier": "123456", "password": "A" * (70 * 1024)})
    r_big = client.post("/api/auth/login", data=oversized, content_type="application/json", base_url=BASE_URL)
    assert r_big.status_code == 413
    assert r_big.is_json
    assert "error" in r_big.get_json()

    # 404 e 405 sempre JSON
    r_404 = client.get("/api/nao-existe", base_url=BASE_URL)
    assert r_404.status_code == 404 and r_404.is_json
    r_405 = client.put("/api/health", base_url=BASE_URL)
    assert r_405.status_code == 405 and r_405.is_json


def test_security_headers_and_cache_control(app, codes):
    client, _, _, _ = _register(app, codes)
    resp = client.get("/api/schedules", base_url=BASE_URL)
    assert resp.status_code == 200
    assert resp.headers.get("X-Content-Type-Options") == "nosniff"
    assert resp.headers.get("X-Frame-Options") == "DENY"
    assert resp.headers.get("Referrer-Policy") == "strict-origin-when-cross-origin"
    assert "max-age=31536000" in (resp.headers.get("Strict-Transport-Security") or "")
    assert resp.headers.get("Cache-Control") == "no-store"


def test_password_min_length_and_nul_byte_sanitization(app):
    client = app.test_client()
    # Senha curta (< 8) rejeitada com 422
    r_short = client.post(
        "/api/auth/register",
        json={
            "role": "student",
            "name": "Aluno Curto",
            "ra": "9911223",
            "email": "curto@example.org",
            "password": "1234567",
            "course": "ES1A",
        },
        base_url=BASE_URL,
    )
    assert r_short.status_code == 422
    assert "password" in r_short.get_json()["fields"]

    # NUL bytes nunca provocam 500 no PostgreSQL
    r_nul = client.post(
        "/api/auth/register",
        json={
            "role": "student",
            "name": "Nome\x00Invalido",
            "ra": "99112\x0024",
            "email": "nul\x00@example.org",
            "password": "senha-valida-1234",
            "course": "ES1A",
        },
        base_url=BASE_URL,
    )
    assert r_nul.status_code in (201, 422)
    assert r_nul.status_code != 500


def test_startup_rejects_wildcard_cors_and_placeholder_secret():
    with patch.dict(os.environ, {"CORS_ORIGINS": "*"}), pytest.raises(ValueError, match="CORS_ORIGINS"):
        create_app()

    with (
        patch.dict(os.environ, {"JWT_SECRET_KEY": "troque-por-uma-chave-longa-e-aleatoria"}),
        pytest.raises(ValueError, match="JWT_SECRET_KEY"),
    ):
        create_app()


def test_rate_limiter_returns_json_429_with_retry_after():
    with patch.dict(os.environ, {"RATE_LIMIT_ENABLED": "True"}):
        rl_app = create_app()
        rl_app.testing = True
        rl_app.config["RATE_LIMIT_ENABLED"] = True
    reset_rate_limiter()
    client = rl_app.test_client()
    statuses = []
    last_resp = None
    for _ in range(16):
        last_resp = client.post(
            "/api/auth/login",
            json={"identifier": "99999999", "password": "wrong-password-123"},
            base_url=BASE_URL,
        )
        statuses.append(last_resp.status_code)
    assert statuses[:15] == [401] * 15
    assert statuses[15] == 429
    assert last_resp.is_json
    assert int(last_resp.headers.get("Retry-After", "0")) >= 1

    # Password spraying (identificadores distintos do mesmo IP) bloqueado no limite global por IP (30/min)
    reset_rate_limiter()
    spray_statuses = [
        client.post(
            "/api/auth/login",
            json={"identifier": f"spray-{i}", "password": "wrong-password-123"},
            base_url=BASE_URL,
        ).status_code
        for i in range(31)
    ]
    assert spray_statuses[:30] == [401] * 30
    assert spray_statuses[30] == 429


# ==================== 2. REVOGAÇÃO SERVER-SIDE DE JWT NO LOGOUT ====================


def test_logout_revokes_jwt_server_side(app, codes):
    client, csrf, _, creds = _register(app, codes)
    # Clona cookies da sessão autenticada antes do logout (simula cookie roubado em lab)
    stolen_client = app.test_client()
    login_resp = stolen_client.post(
        "/api/auth/login",
        json={"identifier": creds["ra"], "password": creds["password"]},
        base_url=BASE_URL,
    )
    assert login_resp.status_code == 200
    assert stolen_client.get("/api/auth/me", base_url=BASE_URL).status_code == 200

    # Sessão original faz logout -> incrementa token_version no Postgres
    out = client.post("/api/auth/logout", headers={"X-CSRF-TOKEN": csrf}, base_url=BASE_URL)
    assert out.status_code == 200

    # O JWT clonado (antes do logout) deve ser imediatamente rejeitado no servidor!
    assert stolen_client.get("/api/auth/me", base_url=BASE_URL).status_code == 401
    assert stolen_client.get("/api/prefs", base_url=BASE_URL).status_code == 401
    assert stolen_client.get("/api/slots", base_url=BASE_URL).status_code == 401


# ==================== 3. GOOGLE OAUTH (MOCKADO): PRE-HIJACKING & EDGE CASES ====================


def test_google_oauth_blocks_pre_hijacking_and_unverified_email(app, codes):
    _, _, _, creds = _register(app, codes, email="vitima.oauth@example.org")

    with patch.dict(os.environ, {"GOOGLE_CLIENT_ID": "test-client.apps.googleusercontent.com"}):
        g_app = create_app()
        g_app.testing = True
    client = g_app.test_client()

    # 1. Pre-hijacking: conta criada por senha com o mesmo e-mail NÃO é auto-vinculada (409)
    hijack_payload = {
        "iss": "https://accounts.google.com",
        "sub": "google-sub-vitima-01",
        "email": creds["email"],
        "email_verified": True,
        "name": "Vítima Real",
        "picture": "https://lh3.googleusercontent.com/a/photo",
    }
    with patch("api.auth.services.google_id_token.verify_oauth2_token", return_value=hijack_payload):
        r = client.post("/api/auth/google", json={"credential": "jwt"}, base_url=BASE_URL)
        assert r.status_code == 409

    # 2. email_verified string "false" (truthy em Python!) deve ser rejeitado com 401
    bad_verified = {**hijack_payload, "email": "outro@example.org", "email_verified": "false"}
    with patch("api.auth.services.google_id_token.verify_oauth2_token", return_value=bad_verified):
        r = client.post("/api/auth/google", json={"credential": "jwt"}, base_url=BASE_URL)
        assert r.status_code == 401

    # 3. Falha de rede/transporte com Google retorna 503 JSON (não 401 enganoso)
    with patch("api.auth.services.google_id_token.verify_oauth2_token", side_effect=RequestException("timeout")):
        r = client.post("/api/auth/google", json={"credential": "jwt"}, base_url=BASE_URL)
        assert r.status_code == 503 and r.is_json


# ==================== 4. ISOLAMENTO, REGRAS DE NEGÓCIO E CONCORRÊNCIA ====================


def test_user_isolation_self_booking_limit_and_past_slot_guards(app, codes):
    mon_ihc, mon_ihc_csrf, _, _ = _register(app, codes, role="monitor", offering_id="off-ihc")
    mon_es, mon_es_csrf, _, _ = _register(app, codes, role="monitor", offering_id="off-es")
    stu_a, stu_a_csrf, _, _ = _register(app, codes, role="student")
    stu_b, stu_b_csrf, _, _ = _register(app, codes, role="student")

    # Estudante não acessa painel de monitor nem publica horário
    assert stu_a.get("/api/schedules/monitor", base_url=BASE_URL).status_code == 403
    assert (
        stu_a.post(
            "/api/slots",
            json={"date": (date.today() + timedelta(days=5)).isoformat(), "time": "14:00 - 14:40", "capacity": 2, "professor_code": codes["off-ihc"]},
            headers={"X-CSRF-TOKEN": stu_a_csrf},
            base_url=BASE_URL,
        ).status_code
        == 403
    )

    # Monitor não pode agendar na própria disciplina (403)
    slot_ihc = _publish_slot(mon_ihc, mon_ihc_csrf, codes, "off-ihc", days_ahead=11)
    r_self = mon_ihc.post(
        "/api/schedules",
        json={"slot_id": slot_ihc["id"], "topic": "Auto agendamento proibido"},
        headers={"X-CSRF-TOKEN": mon_ihc_csrf},
        base_url=BASE_URL,
    )
    assert r_self.status_code == 403

    # Estudante A agenda; Estudante B e Monitor de outra disciplina NÃO podem alterar nem ver
    bk_a = stu_a.post(
        "/api/schedules",
        json={"slot_id": slot_ihc["id"], "topic": "Dúvida privada do aluno A"},
        headers={"X-CSRF-TOKEN": stu_a_csrf},
        base_url=BASE_URL,
    )
    assert bk_a.status_code == 201
    bk_id = bk_a.get_json()["schedule"]["id"]

    assert stu_b.get("/api/schedules", base_url=BASE_URL).get_json()["schedules"] == []
    assert (
        stu_b.patch(
            f"/api/schedules/{bk_id}/status",
            json={"status": "Cancelado"},
            headers={"X-CSRF-TOKEN": stu_b_csrf},
            base_url=BASE_URL,
        ).status_code
        == 404
    )
    assert (
        mon_es.patch(
            f"/api/schedules/{bk_id}/status",
            json={"status": "Concluído"},
            headers={"X-CSRF-TOKEN": mon_es_csrf},
            base_url=BASE_URL,
        ).status_code
        == 404
    )

    # Limite server-side de 4 agendamentos futuros ativos
    for offset in (12, 13, 14):
        s = _publish_slot(mon_ihc, mon_ihc_csrf, codes, "off-ihc", days_ahead=offset)
        r = stu_a.post(
            "/api/schedules",
            json={"slot_id": s["id"], "topic": f"Agendamento ativo {offset}"},
            headers={"X-CSRF-TOKEN": stu_a_csrf},
            base_url=BASE_URL,
        )
        assert r.status_code == 201

    slot_5 = _publish_slot(mon_ihc, mon_ihc_csrf, codes, "off-ihc", days_ahead=15)
    r_5 = stu_a.post(
        "/api/schedules",
        json={"slot_id": slot_5["id"], "topic": "Quinto agendamento deve bloquear"},
        headers={"X-CSRF-TOKEN": stu_a_csrf},
        base_url=BASE_URL,
    )
    assert r_5.status_code == 409

    # Paginação retrocompatível em /slots e /schedules + proteção contra Unicode/overflow
    r_pag = stu_a.get("/api/schedules?limit=2&offset=0", base_url=BASE_URL)
    assert r_pag.status_code == 200 and len(r_pag.get_json()["schedules"]) == 2
    assert stu_a.get("/api/schedules?limit=abc", base_url=BASE_URL).status_code == 422
    assert stu_a.get("/api/schedules?limit=²", base_url=BASE_URL).status_code == 422
    assert stu_a.get("/api/schedules?offset=99999999999999999999", base_url=BASE_URL).status_code == 422

    # Slot passado não pode ser cancelado nem reagendado pelo aluno
    with app.app_context():
        past_day = date.today() - timedelta(days=2)
        past_slot_id = db.session.execute(
            text(
                """
                INSERT INTO slots (offering_id, date, start_time, end_time, capacity)
                VALUES ('off-ihc', :d, :st, :et, 3) RETURNING id
                """
            ),
            {"d": past_day, "st": time(14, 0), "et": time(14, 40)},
        ).scalar_one()
        stu_b_id = stu_b.get("/api/auth/me", base_url=BASE_URL).get_json()["user"]["id"]
        past_bk_id = db.session.execute(
            text(
                """
                INSERT INTO bookings (protocol, student_id, slot_id, topic, status)
                VALUES ('#MON-2026-999', :u, :s, 'Sessão passada', 'Confirmado') RETURNING id
                """
            ),
            {"u": stu_b_id, "s": past_slot_id},
        ).scalar_one()
        db.session.commit()

    assert (
        stu_b.patch(
            f"/api/schedules/{past_bk_id}/status",
            json={"status": "Cancelado"},
            headers={"X-CSRF-TOKEN": stu_b_csrf},
            base_url=BASE_URL,
        ).status_code
        == 409
    )
    assert (
        stu_b.patch(
            f"/api/schedules/{past_bk_id}/slot",
            json={"slot_id": slot_5["id"]},
            headers={"X-CSRF-TOKEN": stu_b_csrf},
            base_url=BASE_URL,
        ).status_code
        == 409
    )


def test_concurrent_same_time_different_offerings_conflict_race(app, codes):
    """Regressão BD-04/M-06: 2 reservas concorrentes no mesmo dia/horário em disciplinas distintas."""
    mon_ihc, mon_ihc_csrf, _, _ = _register(app, codes, role="monitor", offering_id="off-ihc")
    mon_es, mon_es_csrf, _, _ = _register(app, codes, role="monitor", offering_id="off-es")
    student, student_csrf, _, _ = _register(app, codes, role="student")

    for i in range(3):
        days = 25 + i
        s1 = _publish_slot(mon_ihc, mon_ihc_csrf, codes, "off-ihc", days_ahead=days, band="15:00 - 15:40")
        s2 = _publish_slot(mon_es, mon_es_csrf, codes, "off-es", days_ahead=days, band="15:00 - 15:40")
        barrier = Barrier(2)

        def book(slot_id, b=barrier):
            b.wait(timeout=10)
            return student.post(
                "/api/schedules",
                json={"slot_id": slot_id, "topic": "Teste corrida conflito"},
                headers={"X-CSRF-TOKEN": student_csrf},
                base_url=BASE_URL,
            ).status_code

        with ThreadPoolExecutor(max_workers=2) as pool:
            f1 = pool.submit(book, s1["id"])
            f2 = pool.submit(book, s2["id"])
            assert sorted([f1.result(), f2.result()]) == [201, 409]


# ==================== 5. PROPERTY-BASED TESTS (HYPOTHESIS) ====================


@given(st.text(max_size=250))
@settings(max_examples=80, deadline=None)
def test_pbt_clean_text_idempotent_and_control_free(raw):
    cleaned = clean_text(raw)
    assert clean_text(cleaned) == cleaned
    assert "\x00" not in cleaned
    assert all(ord(ch) >= 32 and ord(ch) != 127 for ch in cleaned)


@given(st.one_of(st.none(), st.integers(), st.text(max_size=600)))
@settings(max_examples=80, deadline=None)
def test_pbt_sanitize_avatar_url_invariants(raw):
    res = _sanitize_avatar_url(raw)
    if res is not None:
        assert res.startswith("https://")
        assert len(res) <= 500
        assert res == res.strip()


@given(
    st.fixed_dictionaries(
        {
            "theme": st.sampled_from(["light", "dark", "contrast"]),
            "fontScale": st.floats(min_value=0.9, max_value=1.25, allow_nan=False, allow_infinity=False),
            "reducedMotion": st.booleans(),
            "icsReminderMinutes": st.sampled_from([0, 15, 30, 60]),
            "cvdFilter": st.sampled_from(["none", "deuteranopia", "protanopia", "tritanopia", "achromatopsia"]),
        }
    )
)
@settings(max_examples=60, deadline=None)
def test_pbt_validate_preferences_idempotent(prefs):
    first = _validate_preferences(prefs)
    second = _validate_preferences(first)
    assert first == second
