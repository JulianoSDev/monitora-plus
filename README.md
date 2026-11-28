# Monitora+ — Sistema de Agendamento de Monitorias Acadêmicas

Sistema web responsivo para agendamento e gestão de monitorias acadêmicas, desenvolvido para a **3ª Avaliação da Aprendizagem — Atividade Avaliativa Integradora** (Engenharia de Software, 1º período, UNIFSA).

## Identificação Acadêmica

- **Instituição / Curso / Turma:** UNIFSA — Engenharia de Software (1º Período · Turma **28M1A**)
- **Equipe e Contribuições:**
  - **Juliano Sávio:** Arquitetura full-stack, frontend responsivo/acessível (WCAG 2.2), integração com API REST, deploy e testes E2E.
  - **Davi:** Engenharia de requisitos, especificação de regras de negócio (`RF`, `RNF`, `RN`) e validação dos fluxos do sistema.
  - **Augusto:** Modelagem de dados, lógica de agendamento/controle de vagas e verificação de cenários de teste.
  - **Allan:** Avaliação heurística de IHC, testes de usabilidade, documentação técnica e revisão de conformidade LGPD.
- **Demonstração Online:**
  - **GitHub Pages:** https://julianosdev.github.io/monitora-plus/
  - **Acesso direto same-origin (servidor de demonstração):** https://win-proportion-lover-stats.trycloudflare.com/monitora/

## Documentação do Projeto

Para facilitar a avaliação de acordo com as etapas do trabalho (**Descrição do problema → Análise de requisitos → Codificação → Documentação**):

- **[Especificação de Requisitos, Modelagem e Lógica de Programação](docs/ESPECIFICACAO_REQUISITOS.md):** descrição do problema, atores, requisitos funcionais (`RF01–RF14`), não funcionais (`RNF01–RNF10`), regras de negócio (`RN01–RN12`), casos de uso, DER (Mermaid) e matriz de rastreabilidade (requisitos ↔ código ↔ testes).
- **[Relatório de Experiência de Uso e Acessibilidade (IHC)](docs/RELATORIO_IHC.md):** avaliação heurística, protocolo de testes de usabilidade (SUS), ética/LGPD e acessibilidade WCAG 2.2.
- **[Contrato da API REST](backend/README.md):** endpoints, payloads, códigos HTTP e regras de segurança.
- **[Guia de Deploy e Operação](backend/DEPLOY.md):** produção com HTTPS/Nginx, variáveis de ambiente e procedimento de rollback.

---

## Objetivo e Funcionalidades

O Monitora+ substitui o agendamento informal de monitorias (planilhas e mensagens soltas) por um fluxo estruturado com controle de vagas, bloqueio de choques de horário e acessibilidade nativa:

- **Contas e Autenticação:** cadastro e login de **Estudante** e **Monitor(a)** por matrícula/e-mail e senha (bcrypt), com sessão em cookie `HttpOnly` JWT, proteção CSRF em memória (`X-CSRF-TOKEN`) e revogação server-side no logout (`token_version`).
- **Login com Google (OAuth 2.0 / GIS):** autenticação real via Google Identity Services com validação de ID Token no backend, cache em memória de certificados públicos e fluxo de onboarding para completar matrícula e perfil. O conector institucional **Gennera** possui rota dedicada e modal informativo aguardando credenciais oficiais da TI (`503`/`501`).
- **Jornada de Agendamento em 3 Etapas:**
  1. Busca (`/`) e filtragem por disciplina e modalidade, em lista ou grade semanal (`4 horários × 5 dias`).
  2. Calendário mensal com seleção de faixas disponíveis em tempo real.
  3. Descrição da dúvida, validação transacional de vaga e choque de horário no PostgreSQL, emissão de protocolo (`#MON-2026-XXX`) e exportação `.ics` (RFC 5545).
- **Gestão de Agendamentos e Painel do Monitor:** cancelamento, reagendamento preservando protocolo, conclusão de atendimentos com desfazer, e publicação/exclusão segura de horários (mediante código privado da disciplina validado em bcrypt).
- **Central de Configurações e Acessibilidade (WCAG 2.2):** acessível via `Alt + ,`, oferece temas Claro, Escuro e Alto Contraste AAA, escala tipográfica, filtros de daltonismo, espaçamento para dislexia, guia de leitura, leitura em voz alta e VLibras sob demanda. Preferências de interface são sincronizadas por conta no PostgreSQL (`/api/prefs`) com cache local isolado por usuário; exportação JSON e exclusão de conta atendem à LGPD.

---

## Tecnologias Utilizadas

- **Frontend:** HTML5, CSS3 (`styles.css` + `mobile.css`) e JavaScript Vanilla (`api-config.js`, `api.js`, `app.js`), sem framework de build.
- **Backend:** Python 3.12+, Flask 3.1, Flask-SQLAlchemy, Flask-Migrate (Alembic), Flask-JWT-Extended, Flask-CORS, Flask-Bcrypt, `google-auth`, Gunicorn / Waitress.
- **Banco de Dados:** PostgreSQL 17 (`psycopg` 3) com índices parciais, locks transacionais (`FOR UPDATE` e `pg_advisory_xact_lock`) e migrations versionadas.
- **Qualidade e Testes:** `pytest`, `hypothesis` (property-based testing), `ruff`, `node --test`, Playwright e Gitleaks.

---

## Arquitetura Real

```text
Navegador (Desktop / Mobile)
  ├── Frontend estático (GitHub Pages ou servido pelo Flask via SERVE_FRONTEND=True)
  │     └── api.js (credentials: "include", X-CSRF-TOKEN em memória, timeout 15s)
  └── HTTPS / HTTP ──► Proxy reverso (Nginx + Cloudflare Tunnel em produção, ou localhost:8000)
                         └── API Flask (Gunicorn 1w × 4t ou Waitress)
                               ├── Blueprints: /api/auth, /api/offerings, /api/slots, /api/schedules, /api/prefs, /api/health
                               └── PostgreSQL 17 (offerings, users, slots, bookings)
```

---

## Estrutura de Diretórios

```text
├── index.html                  # Interface principal (landing, agendamento, agendamentos, monitor, configurações)
├── styles.css                  # Design system (Claro, Escuro, Alto Contraste e animações)
├── mobile.css                  # Adaptações responsivas e shell mobile (Bottom Tab Bar e sheets)
├── app.js                      # Lógica de interface, acessibilidade, calendário e sincronização com a API
├── api.js                      # Cliente HTTP (cookies, CSRF em memória, tratamento de erros e timeout)
├── api-config.js               # URL pública da API para deploy no GitHub Pages (não contém segredos)
├── assets/
│   └── gennera-icon.svg        # Ícone do modal institucional Gennera
├── backend/
│   ├── app_factory.py          # App factory Flask, pool PG, CORS, headers de segurança e handlers JSON
│   ├── extensions.py           # Instâncias das extensões (db, jwt, bcrypt, cors, migrate)
│   ├── models.py               # Schema SQLAlchemy (referência sincronizada com as migrations)
│   ├── seed.py                 # Carga idempotente das 6 disciplinas e hashes dos códigos docentes
│   ├── wsgi_local.py           # Entrypoint WSGI Waitress para execução nativa local (Windows/Linux)
│   ├── api/                    # Blueprints e services: auth, offerings, slots, schedules, prefs e common
│   ├── migrations/             # Migrations Alembic (5 revisões até o estado RC 1.0)
│   ├── scripts/
│   │   ├── create_env.py       # Gerador seguro de .env com chaves aleatórias (permissão 0600)
│   │   └── seed_demo_offline.py# Dados fictícios reproduzíveis para contingência offline local
│   ├── tests/                  # Suítes pytest (integração, segurança, concorrência e Hypothesis PBT)
│   ├── .env.example            # Modelo seguro de configuração (sem segredos reais)
│   ├── Dockerfile              # Imagem Python 3.12-slim com usuário não-root
│   ├── docker-compose.yml      # Orquestração API + PostgreSQL 17 (ajustada para baixa RAM)
│   ├── pyproject.toml          # Configuração de ruff e pytest
│   ├── requirements.txt        # Dependências de produção
│   ├── requirements-dev.txt    # Dependências apenas de desenvolvimento/testes
│   ├── README.md               # Contrato completo da API REST
│   └── DEPLOY.md               # Guia de deploy, operação e rollback
├── tests/
│   ├── api.test.cjs            # Testes unitários do cliente HTTP (node --test)
│   ├── e2e.rc1.cjs             # Suíte Playwright E2E local (regressões, a11y, temas, falhas HTTP)
│   └── frontend.e2e.cjs        # Suíte Playwright E2E ponta a ponta (monitor + estudante)
├── docs/
│   ├── ESPECIFICACAO_REQUISITOS.md # Requisitos (RF/RNF/RN), casos de uso, DER e lógica de programação
│   ├── RELATORIO_IHC.md            # Relatório de experiência de uso e acessibilidade (IHC)
│   └── ci.workflow.yml.example     # Modelo de pipeline GitHub Actions (Node, Ruff, Pytest + PG 17, Gitleaks)
└── package.json
```

---

## Pré-requisitos

- **Python 3.12+**
- **PostgreSQL 17** (local ou via Docker Compose)
- **Node.js 20+** (para testes unitários do cliente HTTP e suítes Playwright)

---

## Instalação e Configuração Local

### 1. Clonar o repositório e instalar dependências

```bash
git clone https://github.com/JulianoSDev/monitora-plus.git
cd monitora-plus

# Backend (ambiente virtual isolado)
cd backend
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows (PowerShell): .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install -r requirements-dev.txt   # opcional: apenas para lint e testes
cd ..

# Frontend / testes Node & Playwright (opcional)
npm ci
```

### 2. Configurar variáveis de ambiente (`backend/.env`)

Copie `backend/.env.example` para `backend/.env` e ajuste os valores. **Nunca versione o `.env` real.**

Distinção importante de segurança:
- **Identificadores públicos** (podem aparecer no frontend ou em ambiente de demo): `api-config.js` (URL pública da API), `GOOGLE_CLIENT_ID` (OAuth Web Client ID), `CORS_ORIGINS`, `TIMEZONE`.
- **Segredos privados** (exclusivos do `.env` no servidor): `SECRET_KEY`, `JWT_SECRET_KEY`, `POSTGRES_PASSWORD`, senha em `SQLALCHEMY_DATABASE_URI`, `PROFESSOR_CODES_JSON` e `GENNERA_API_TOKEN`.

Para desenvolvimento **HTTP local** (sem Docker), configure em `backend/.env`:

```env
SQLALCHEMY_DATABASE_URI=postgresql+psycopg://postgres:SUA_SENHA@127.0.0.1:5432/monitora
SECRET_KEY=gere-com-secrets-token-hex-32-minimo-32-caracteres
JWT_SECRET_KEY=gere-outra-chave-com-secrets-token-hex-32
JWT_COOKIE_SECURE=False
JWT_COOKIE_SAMESITE=Lax
CORS_ORIGINS=http://localhost:8000,http://127.0.0.1:8000,http://localhost:5500,http://127.0.0.1:5500
SERVE_FRONTEND=True
PROXY_FIX_HOPS=0
TIMEZONE=America/Sao_Paulo
```

### 3. Aplicar Migrations e Seed das Disciplinas

Crie o banco `monitora` no PostgreSQL e execute (dentro de `backend/`):

```bash
flask --app "app_factory:create_app()" db upgrade
python seed.py
```

---

## Execução Local

### Opção A — Modo Unificado Same-Origin (recomendado para desenvolvimento e apresentação local)

Com `SERVE_FRONTEND=True` no `backend/.env`, o próprio Flask serve o frontend (allowlist restrita) e a API na mesma origem, eliminando problemas de cookies cross-site:

```bash
cd backend
python app_factory.py
# ou com Waitress (4 threads): pip install waitress && python wsgi_local.py
```

Acesse **`http://localhost:8000/`**.

### Opção B — Docker Compose

```bash
cd backend
python scripts/create_env.py
# Para HTTP local sem HTTPS, ajuste JWT_COOKIE_SECURE=False e JWT_COOKIE_SAMESITE=Lax no .env
docker compose up -d --build --wait
```

Sirva a raiz do repositório em `http://localhost:5500` (ex.: `python -m http.server 5500`) usando o mesmo hostname (`localhost`) nos dois lados.

---

## Execução dos Testes

### 1. Testes unitários do cliente HTTP (sem banco)

```bash
npm test
```

### 2. Lint Python (`ruff`) e testes de integração, segurança, concorrência e PBT (`pytest`)

Execute **apenas contra um banco PostgreSQL descartável** (os testes executam `TRUNCATE` nas tabelas):

```bash
cd backend
ruff check .

# Configure SQLALCHEMY_DATABASE_URI apontando para um banco descartável (ex.: monitora_test),
# JWT_COOKIE_SECURE=True, JWT_COOKIE_SAMESITE=None, PROFESSOR_CODES_JSON com 6 disciplinas
# e MONITORA_TEST_DATABASE=1:
flask --app "app_factory:create_app()" db upgrade
python seed.py
pytest -v
```

### 3. Testes End-to-End com Playwright

Com o servidor local rodando em `http://localhost:8000` (`SERVE_FRONTEND=True`, banco descartável populado com `seed.py`):

```bash
npm run test:e2e:local
# ou a suíte completa monitor + estudante:
MONITORA_E2E_ORIGIN=http://localhost:8000/ \
MONITORA_E2E_API_URL=http://localhost:8000/api \
MONITORA_E2E_PROFESSOR_CODE=SEU_CODIGO_IHC \
npm run test:e2e
```

---

## Contingência Offline para Apresentação

Caso haja queda de internet ou indisponibilidade do túnel público durante a apresentação, o sistema pode ser demonstrado 100% localmente com dados fictícios reproduzíveis (**sem qualquer bypass de autenticação em produção**):

1. Configure `backend/.env` em modo HTTP local (`JWT_COOKIE_SECURE=False`, `JWT_COOKIE_SAMESITE=Lax`, `SERVE_FRONTEND=True`).
2. Aplique as migrations e popule o banco local com dados demonstrativos (o script recusa rodar se `JWT_COOKIE_SECURE=True`):

```bash
cd backend
flask --app "app_factory:create_app()" db upgrade
python seed.py
MONITORA_DEMO_SEED=1 python scripts/seed_demo_offline.py
python app_factory.py
```

3. Abra `http://localhost:8000/` e utilize as credenciais fictícias exibidas no terminal pelo script (`aluno.demo` / `monitor.demo`, com horários futuros criados nas 6 disciplinas). Sem internet, Google OAuth, fontes externas e VLibras degradam graciosamente mantendo todo o fluxo principal funcional.

---

## Limitações Conhecidas

- **Quick Tunnel efêmero em demonstração pública:** o endereço `*.trycloudflare.com` muda caso o processo do túnel seja reiniciado; nesse caso `api-config.js` precisa ser atualizado para o GitHub Pages.
- **Cookies de terceiros no modo GitHub Pages → API externa:** navegadores com bloqueio estrito de cookies cross-site podem recusar cookies `SameSite=None`. O frontend detecta essa situação e orienta o usuário; o modo unificado (`/monitora/` ou `http://localhost:8000/`) não sofre dessa restrição.
- **Integração Gennera (UNIFSA):** depende de credenciais SAML/Webservice fornecidas pela TI institucional; enquanto não homologada, retorna `503`/`501` de forma explícita.
- **Rate limiter in-memory:** o limitador de taxa da API protege instâncias single-worker (como a TV Box JotaNode); em deploys multi-worker/multi-nó futuros, recomenda-se centralizar em Redis ou no proxy reverso.
