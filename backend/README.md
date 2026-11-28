# Backend do Monitora+ (Flask + PostgreSQL 17)

API REST do sistema de agendamento de monitorias acadêmicas. Utiliza SQL parametrizado explícito (`sqlalchemy.text`), migrations Alembic, sessões em cookies `HttpOnly` com JWT + CSRF e revogação server-side no logout.

---

## Estrutura

```text
backend/
├── app_factory.py        # App factory, pool PG, CORS, headers de segurança, handlers JSON
├── extensions.py         # Instâncias db, jwt, bcrypt, cors, migrate
├── models.py             # Schema de referência sincronizado com Alembic
├── seed.py               # Carga idempotente das 6 disciplinas (sem db.create_all por padrão)
├── wsgi_local.py         # Entrypoint Waitress local (opcional para Windows)
├── migrations/           # 5 revisões Alembic (schema inicial até índices RC 1.0 + token_version)
├── scripts/
│   ├── create_env.py     # Gera .env seguro com permissão 0600 (nunca sobrescreve)
│   └── seed_demo_offline.py # Carga fictícia opt-in para demonstração local offline
├── tests/
│   ├── test_backend.py               # Regressões de integração e concorrência
│   └── test_security_and_regressions.py # Segurança, isolamento, rate limit e Hypothesis PBT
└── api/
    ├── __init__.py       # Blueprint /api + GET /api/health
    ├── common.py         # clean_text, get_json_body (strict JSON), paginação, Origin check, rate limiter
    ├── auth/             # Cadastro, login, logout (revogação JWT), Google OAuth, Gennera, /me
    ├── offerings/        # Disciplinas com monitores e contagem de vagas futuras (CTEs)
    ├── slots/            # Horários futuros, publicação por monitor e soft-delete seguro
    ├── schedules/        # Agendamentos, reagendamento, status, bloqueio de choque (advisory lock)
    └── prefs/            # Sincronização de preferências visuais/acessibilidade por conta (JSONB)
```

---

## Execução Local (HTTP)

1. Crie o banco PostgreSQL (ex.: `createdb monitora`) e configure `backend/.env` a partir de `backend/.env.example`, usando `SQLALCHEMY_DATABASE_URI` apontando para `127.0.0.1:5432`, `JWT_COOKIE_SECURE=False`, `JWT_COOKIE_SAMESITE=Lax` e `SERVE_FRONTEND=True`.
2. Instale dependências, rode migrations e seed:

```bash
cd backend
python -m venv .venv
# ative o venv
pip install -r requirements.txt
flask --app "app_factory:create_app()" db upgrade
python seed.py
```

3. Suba a API na porta **8000** (mesma porta esperada pelo frontend em `localhost`):

```bash
python app_factory.py
# ou: flask --app "app_factory:create_app()" run --host 127.0.0.1 --port 8000
```

---

## Autenticação, CSRF e Headers

- O JWT trafega exclusivamente em cookie `HttpOnly` (`access_token_cookie`) com claim `tv` (`token_version`).
- `POST /api/auth/logout` incrementa `token_version` no banco, revogando imediatamente o JWT no servidor.
- Rotas de escrita (`POST`, `PUT`, `PATCH`, `DELETE`) autenticadas exigem header `X-CSRF-TOKEN` (retornado em `csrf_token` no JSON de `/auth/login`, `/auth/register`, `/auth/google` e `/auth/me`).
- Requisições com corpo exigem `Content-Type: application/json` (`415` caso contrário, prevenindo Login CSRF) e respeitam limite de **64 KB** (`413` JSON).
- Todos os erros HTTP (`400`, `401`, `403`, `404`, `405`, `413`, `415`, `429`, `500`) retornam JSON com `{"error": "..."}`.

---

## Endpoints

### Saúde
- `GET /api/health` → `200 {"status": "ok"}` ou `503 {"status": "unavailable"}`.

### Autenticação (`/api/auth`)
- `GET /api/auth/providers` — status público de `google` (`enabled`, `client_id`) e `gennera` (`enabled`).
- `POST /api/auth/register` — cria `student` ou `monitor` (mínimo 8 caracteres na senha; monitor exige `offering_id` e `professor_code`).
- `POST /api/auth/login` — autentica por matrícula ou e-mail + senha; retorna `{user, csrf_token}`.
- `POST /api/auth/google` — valida ID Token do Google (com cache de certificados e proteção contra pre-hijacking); retorna sessão ou `needs_onboarding` + `onboarding_token`.
- `POST /api/auth/google/complete` — finaliza cadastro após onboarding Google.
- `POST /api/auth/gennera` — conector institucional (retorna `503`/`501` até homologação com credenciais da TI).
- `POST /api/auth/logout` *(autenticado + CSRF)* — revoga JWT no servidor e remove cookies.
- `GET /api/auth/me` *(autenticado)* — retorna `{user, csrf_token}` (`user` inclui `avatar_url` e `has_google`).
- `DELETE /api/auth/me` *(autenticado + CSRF)* — exclui conta e agendamentos em cascata (LGPD).

### Disciplinas (`/api/offerings`)
- `GET /api/offerings` — lista as 6 disciplinas com monitores e `remaining_total` de vagas futuras.

### Horários (`/api/slots`)
- `GET /api/slots?offering_id=&limit=200&offset=0` *(autenticado)* — lista horários futuros com `capacity`, `occupied`, `remaining`.
- `POST /api/slots` *(monitor + CSRF)* — publica faixa de 40 min validando `professor_code` da disciplina.
- `DELETE /api/slots/<id>` *(monitor da disciplina + CSRF)* — exclusão lógica (`deleted_at`), bloqueada com `409` se houver reservas confirmadas.

### Agendamentos (`/api/schedules`)
- `GET /api/schedules?status=&limit=200&offset=0` *(autenticado)* — agendamentos do usuário logado.
- `POST /api/schedules` *(autenticado + CSRF)* — cria reserva com lock por usuário + lock do slot, limite de 4 agendamentos futuros ativos e bloqueio obrigatório de choque de horário.
- `GET /api/schedules/monitor?scope=active|all&limit=200&offset=0` *(monitor)* — agendamentos da disciplina do monitor (inclui dados do estudante).
- `PATCH /api/schedules/<id>/slot` *(dono + CSRF)* — reagenda mantendo o mesmo protocolo (bloqueado se o horário atual já passou).
- `PATCH /api/schedules/<id>/status` *(dono ou monitor da disciplina + CSRF)* — alterna `Confirmado ↔ Cancelado` (dono, apenas horários futuros) e `Confirmado ↔ Concluído` (monitor).

### Preferências (`/api/prefs`)
- `GET /api/prefs` *(autenticado, 1 consulta SQL)* — retorna `{preferences, updated_at}`.
- `PUT /api/prefs` *(autenticado + CSRF)* — persiste whitelist em **camelCase** (`theme`, `colorMode`, `themePreset`, `uiFont`, `customAccent`, `customBg`, `customFg`, `fontScale`, `defaultLayout`, `confirmBeforeBook`, `pauseDistractions`, `reducedMotion`, `dyslexiaSpacing`, `readingMask`, `extraFocus`, `largeTargets`, `cvdFilter`, `autoIcsHint`, `icsReminderMinutes`, `vlibras`). `blockConflicts` é rejeitado com `422` pois o bloqueio de choques é sempre obrigatório no servidor.
- `DELETE /api/prefs` *(autenticado + CSRF)* — limpa preferências mantendo `updated_at` preenchido (reset rastreado).
