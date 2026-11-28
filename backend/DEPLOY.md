# Deploy, Operação e Rollback — Monitora+

Este documento cobre dois cenários reais de operação do Monitora+:
1. **Deploy por Docker Compose** (qualquer VPS Linux com Docker e PostgreSQL 17).
2. **Operação e Rollback na TV Box JotaNode** (host ARMv7l de produção com `systemd`, `nginx`, `postgresql@17-main` e `monitora-quick-tunnel`).

---

## 1. Deploy via Docker Compose (Ambiente Limpo)

```bash
git clone https://github.com/JulianoSDev/monitora-plus.git ~/monitora-plus
cd ~/monitora-plus/backend
python3 scripts/create_env.py
docker compose --profile demo up -d --build --wait
docker compose ps
curl -fsS http://127.0.0.1:8000/api/health
curl -fsS http://127.0.0.1:8000/api/offerings
```

- `scripts/create_env.py` cria `.env` com permissão `0600` (atômico via `os.open`) contendo chaves aleatórias independentes (`SECRET_KEY`, `JWT_SECRET_KEY`, `POSTGRES_PASSWORD`, `PROFESSOR_CODES_JSON`) e nunca sobrescreve um `.env` existente.
- O container `api` executa como usuário não-root (`appuser`) com Gunicorn em `1 worker × 4 threads`, `--worker-tmp-dir /dev/shm`, `--timeout 30` e `--max-requests 1000` (dimensionado para baixa RAM).
- O container `db` (PostgreSQL 17) inicia com `shared_buffers=64MB`, `work_mem=2MB` e `max_connections=25` dentro de `mem_limit: 256m`.
- Em produção HTTPS (`JWT_COOKIE_SECURE=True`), remova origens `http://localhost:*` de `CORS_ORIGINS` e configure apenas as origens HTTPS autorizadas.
- **Nunca use `docker compose down -v` em produção**, pois remove o volume do banco de dados.

---

## 2. Testes com PostgreSQL Descartável (Docker)

A imagem de produção exclui `tests/` e `requirements-dev.txt` via `.dockerignore`. Para rodar a suíte completa contra um banco descartável em Docker:

```bash
cd ~/monitora-plus/backend
docker compose -p monitora-plus-test up -d --wait db
# Aponte SQLALCHEMY_DATABASE_URI para o Postgres descartável e rode via .venv local:
MONITORA_TEST_DATABASE=1 .venv/bin/pytest -v
docker compose -p monitora-plus-test down -v
```

---

## 3. Infraestrutura Atual (JotaNode TV Box) e Procedimento de Rollback

Infraestrutura ativa no nó `jotanode` (ARMv7l, 952 MB RAM):
- **Release atual (symlink):** `/srv/jotanode/apps/monitora/current`
- **Releases versionados:** `/srv/jotanode/apps/monitora/releases/<release-id>`
- **Serviços systemd:** `monitora-api`, `postgresql@17-main`, `nginx`, `monitora-quick-tunnel`
- **Banco de dados:** `monitora_demo` (PostgreSQL 17)
- **Arquivo de segredos:** `backend/.env` (propriedade `root:monitora`, permissão `0640`)

> **Regra operacional crítica:** **NUNCA reinicie `monitora-quick-tunnel`** durante um deploy ou rollback da aplicação — reiniciar o processo do Quick Tunnel altera a URL pública `*.trycloudflare.com`.

### Checklist de Deploy Seguro (somente após autorização)

1. **Backup lógico pré-deploy do PostgreSQL:**
   ```bash
   sudo -u postgres pg_dump -Fc monitora_demo > /srv/jotanode/backups/monitora_demo_$(date +%Y%m%d_%H%M%S).dump
   ```
2. **Preparar nova pasta de release** em `/srv/jotanode/apps/monitora/releases/<novo-release>` (copiando o `.env` com `chown root:monitora && chmod 640`, preservando `api-config.js` se necessário).
3. **Aplicar migrations** apontando para o novo release:
   ```bash
   cd /srv/jotanode/apps/monitora/releases/<novo-release>/backend
   sudo -u monitora /srv/jotanode/apps/monitora/venv/bin/flask --app "app_factory:create_app()" db upgrade
   ```
4. **Trocar symlink atomicamente e reiniciar apenas `monitora-api`:**
   ```bash
   sudo ln -sfn /srv/jotanode/apps/monitora/releases/<novo-release> /srv/jotanode/apps/monitora/current
   sudo systemctl restart monitora-api
   ```
5. **Validar saúde sem tocar no túnel:**
   ```bash
   systemctl is-active monitora-api postgresql@17-main nginx monitora-quick-tunnel
   curl -fsS http://127.0.0.1:8000/api/health
   curl -fsS http://127.0.0.1:8000/api/auth/providers
   ```

### Procedimento de Rollback Imediato

Caso qualquer regressão ocorra após um deploy:

1. **Reverter migration (se a nova release aplicou revisão Alembic):**
   ```bash
   cd /srv/jotanode/apps/monitora/current/backend
   sudo -u monitora /srv/jotanode/apps/monitora/venv/bin/flask --app "app_factory:create_app()" db downgrade d7a4e8c31f09
   ```
2. **Apontar o symlink de volta para a release anterior preservada:**
   ```bash
   sudo ln -sfn /srv/jotanode/apps/monitora/releases/ceb242c-security-20261126 /srv/jotanode/apps/monitora/current
   sudo systemctl restart monitora-api
   ```
3. **Restaurar dump do PostgreSQL (somente se houve dano de dados):**
   ```bash
   sudo systemctl stop monitora-api
   sudo -u postgres pg_restore --clean --if-exists -d monitora_demo /srv/jotanode/backups/<arquivo>.dump
   sudo systemctl start monitora-api
   ```
4. **Confirmar serviços ativos** (verificando que o PID de `monitora-quick-tunnel` permaneceu inalterado).

---

## 4. Alternativa Futura com Domínio Próprio (Caddy)

Para eliminar a dependência de cookies cross-site (`SameSite=None`) e de Quick Tunnels efêmeros, utilize `Caddyfile.example` apontando o registro DNS `A` para `<IP_SERVIDOR>` com portas `80/443` liberadas:

```bash
sudo caddy validate --config /etc/caddy/Caddyfile
sudo systemctl reload caddy
```
