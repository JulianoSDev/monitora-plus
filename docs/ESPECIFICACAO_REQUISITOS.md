# Especificação de Requisitos, Modelagem e Lógica de Programação — Monitora+

- **Instituição:** Centro Universitário Santo Agostinho (UNIFSA)
- **Curso / Período:** Engenharia de Software — 1º Período
- **Avaliação:** Atividade Interdisciplinar de Desenvolvimento de Software com Documentação Básica
- **Sistema:** Monitora+ — Sistema de Agendamento de Monitorias Acadêmicas
- **Equipe:** Juliano Sávio, Davi, Augusto e Allan

---

## 1. Descrição do Problema

### 1.1 Contexto e Dificuldades Atuais
No cotidiano universitário, a marcação de monitorias acadêmicas costuma acontecer de forma informal — em grupos de mensagens, formulários genéricos ou planilhas manuais. Na prática, esse modelo gera cinco problemas recorrentes:

1. **Falta de visibilidade de vagas em tempo real:** o estudante não sabe quais horários estão livres, cheios ou cancelados antes de enviar mensagem ao monitor.
2. **Choques de horário e superlotação:** sem validação automática, um mesmo aluno pode agendar dois atendimentos no mesmo horário ou um horário pode receber mais alunos do que a capacidade da sala.
3. **Ausência de histórico e comprovante:** não há protocolo de atendimento, controle de atendimentos concluídos nem registro prévio da dúvida para o monitor se preparar.
4. **Exposição inadequada de dados e falta de controle docente:** qualquer pessoa pode publicar ou alterar horários em planilhas compartilhadas sem autorização da disciplina correspondente.
5. **Barreiras de uso no celular e de acessibilidade:** tabelas largas e fluxos sem suporte a teclado, contraste adequado ou tecnologia assistiva dificultam o uso diário por estudantes em dispositivos móveis.

### 1.2 Objetivo da Solução
O **Monitora+** resolve esses problemas oferecendo uma aplicação web responsiva (frontend HTML/CSS/JS + API REST em Python/Flask + PostgreSQL 17) que centraliza a publicação de horários por monitores autorizados e o agendamento de vagas por estudantes em um fluxo guiado de 3 etapas, com validação transacional no servidor, emissão de protocolo único e recursos nativos de acessibilidade (WCAG 2.2).

### 1.3 Escopo e Limites
- **Dentro do escopo:** cadastro e autenticação (matrícula/e-mail e Google OAuth 2.0), consulta de disciplinas e horários futuros em lista ou grade semanal, agendamento com controle de vagas e choque de horário, cancelamento/reagendamento com desfazer, painel isolado por disciplina para monitores, exportação de compromisso `.ics`, preferências sincronizadas por conta e direitos LGPD (exportação JSON e exclusão de conta).
- **Fora do escopo desta versão:** emissão automática de certificados de horas complementares, chat interno em tempo real e integração produtiva com o portal institucional Gennera (que possui rota e modal preparados aguardando credenciais oficiais da TI da instituição).

---

## 2. Atores e Perfis de Acesso

| Ator | Descrição | Permissões no Sistema |
| --- | --- | --- |
| **Visitante (não autenticado)** | Usuário ainda sem sessão ativa. | Consultar catálogo público de disciplinas (`/api/offerings`), provedores de login (`/api/auth/providers`), criar conta ou autenticar-se. |
| **Estudante (`student`)** | Discente autenticado por matrícula/e-mail ou Google. | Consultar horários futuros, agendar até 4 monitorias ativas simultâneas, baixar `.ics`, cancelar/desfazer e reagendar os próprios agendamentos, gerenciar preferências de acessibilidade, exportar seus dados (JSON) e excluir a própria conta. |
| **Monitor(a) (`monitor`)** | Discente vinculado a exatamente uma disciplina mediante código privado do docente. | Todas as permissões de estudante **em outras disciplinas**, além do **Painel do Monitor** exclusivo da sua disciplina: publicar horários (validando código docente), excluir horários sem reservas confirmadas, visualizar os alunos agendados da sua disciplina e marcar atendimentos como `Concluído` (com opção de desfazer). |

---

## 3. Requisitos Funcionais (RF)

> Os requisitos **RF01 a RF06** mantêm alinhamento direto com o [Relatório de IHC](RELATORIO_IHC.md).

| ID | Requisito Funcional | Prioridade | Critério de Aceitação |
| --- | --- | --- | --- |
| **RF01** | **Cadastro e autenticação por matrícula/e-mail e senha** | Alta | O sistema permite criar contas de `student` (com turma) ou `monitor` (vinculado a uma disciplina mediante código docente), validar campos com feedback inline e iniciar sessão via cookie `HttpOnly` JWT. |
| **RF02** | **Consulta de disciplinas e horários disponíveis** | Alta | O usuário autenticado visualiza as 6 disciplinas com modalidade (`Presencial`, `Online`, `Presencial / Online`), busca textual, filtro por modalidade, alternância entre Lista e Grade Semanal e calendário mensal indicando dias e horários com vagas. |
| **RF03** | **Solicitação e confirmação de atendimento** | Alta | O estudante seleciona disciplina, data/horário disponível, descreve a dúvida (4 a 180 caracteres), revisa o resumo antes de confirmar e recebe comprovante imediato com protocolo único (`#MON-AAAA-NNN`). |
| **RF04** | **Acompanhamento e reagendamento de atendimentos** | Alta | Na aba *Meus Agendamentos*, o usuário consulta seus atendimentos ordenados por prioridade (`Confirmado`, `Concluído`, `Cancelado`) e pode reagendar um horário confirmado mantendo o mesmo protocolo e preservando a vaga antiga até a confirmação do novo horário. |
| **RF05** | **Cancelamento e conclusão com opção de desfazer** | Alta | O estudante pode cancelar um agendamento `Confirmado` e o monitor da disciplina pode marcá-lo como `Concluído`; ambos contam com diálogo de confirmação e opção de **Desfazer** no toast enquanto a operação for válida. |
| **RF06** | **Publicação e gestão de horários pelo monitor** | Alta | O monitor publica novos horários exclusivamente para sua disciplina (data futura até 365 dias, faixa válida de 40 min, capacidade entre 1 e 15 vagas e código docente) e pode excluir horários que não possuam agendamentos confirmados. |
| **RF07** | **Autenticação com Google (OAuth 2.0 / GIS)** | Alta | O usuário pode entrar com conta Google; o backend valida o ID Token junto às chaves públicas do Google e, no primeiro acesso, conduz o onboarding para completar matrícula e perfil (`student` ou `monitor`). |
| **RF08** | **Isolamento do painel por disciplina** | Alta | O monitor visualiza em seu painel apenas os agendamentos pertencentes à sua `offering_id`, podendo alternar entre escopo `active` (confirmados) e `all` (histórico completo da disciplina). |
| **RF09** | **Exportação de agendamento para calendário (`.ics`)** | Média | A partir do comprovante ou de *Meus Agendamentos*, o usuário pode baixar um arquivo `.ics` compatível com o padrão RFC 5545 contendo disciplina, monitor, local, data/hora e protocolo. |
| **RF10** | **Central de Configurações e Acessibilidade** | Alta | Acessível pelo menu ou atalho `Alt + ,`, permite alterar tema (Claro, Escuro, Alto Contraste AAA), escala tipográfica, filtros de daltonismo, espaçamento para dislexia, guia de leitura, foco ampliado, alvos ampliados, leitura em voz alta e VLibras sob demanda. |
| **RF11** | **Sincronização de preferências por conta** | Média | As preferências visuais e de acessibilidade são persistidas em JSONB no PostgreSQL (`/api/prefs`) e restauradas automaticamente após recarregamento (`F5`) ou troca de dispositivo, com isolamento por usuário. |
| **RF12** | **Portabilidade e exclusão de dados (LGPD)** | Alta | O usuário autenticado pode exportar seus dados cadastrais, agendamentos e preferências em JSON e excluir definitivamente sua conta (`/api/auth/me`) mediante confirmação explícita. |
| **RF13** | **Encerramento de sessão com revogação efetiva** | Alta | Ao acionar *Sair*, o sistema limpa os cookies de autenticação e incrementa `token_version` no banco, invalidando imediatamente o JWT no servidor. |
| **RF14** | **Ajuda contextual (FAQ)** | Média | Um modal de ajuda rápida acessível pelo menu do perfil explica os fluxos de agendamento, reagendamento/cancelamento, duração dos atendimentos e acesso de monitores. |

---

## 4. Requisitos Não Funcionais (RNF)

| ID | Categoria | Especificação | Evidência / Verificação |
| --- | --- | --- | --- |
| **RNF01** | **Segurança de Autenticação** | Senhas armazenadas exclusivamente como hash `bcrypt` (mínimo 8 caracteres, máximo 72 bytes); sessão em cookie `HttpOnly` com `SameSite` configurável e proteção CSRF via cabeçalho `X-CSRF-TOKEN` em memória (sem uso de `localStorage` para tokens). | `backend/api/auth/services.py`, `api.js`, `test_security_and_regressions.py` |
| **RNF02** | **Segurança da API e Headers** | Proteção contra SQL Injection (queries 100% parametrizadas), XSS (construção via DOM e sanitização de entradas/URLs `https:`), Login CSRF (validação de `Content-Type: application/json` e `Origin`), rate limiting na autenticação e cabeçalhos `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY` e `Cache-Control: no-store`. | `backend/app_factory.py`, `backend/api/common.py`, `test_security_and_regressions.py` |
| **RNF03** | **Integridade Transacional** | Reservas simultâneas para a última vaga ou no mesmo horário devem ser serializadas no banco de dados sem superlotação nem duplicidade de horário para o mesmo aluno. | `pg_advisory_xact_lock` + `SELECT ... FOR UPDATE` + índices únicos parciais em `backend/api/schedules/services.py` e `models.py` |
| **RNF04** | **Desempenho em Baixo Hardware** | A API deve operar de forma estável em servidor de recursos restritos (TV Box ARMv7, 1 GB RAM) suportando recarregamentos concorrentes sem erros `5xx` nem vazamento de conexões. | Pool SQLAlchemy (`pool_size=4`, `max_overflow=2`), 4 índices compostos na migration `e9f2a1b4c8d3`, CTEs SQL e testes de carga controlados (5–20 req simultâneas com 0% de erro). |
| **RNF05** | **Acessibilidade (WCAG 2.2)** | Interface navegável por teclado (atalho `/`, `Alt + ,`, `ESC`, foco gerenciado em modais), atributos ARIA (`aria-invalid`, `aria-describedby`, `aria-live`), contraste AAA opcional e alvos tocáveis ≥ 44px no mobile. | `index.html`, `styles.css`, `mobile.css`, `app.js`, `tests/e2e.rc1.cjs` |
| **RNF06** | **Responsividade Mobile-First** | Layout adaptável para desktop e smartphone (390px) sem rolagem horizontal indevida (`0px` de overflow), com Bottom Tab Bar e rodapé fixo de ação no mobile. | `mobile.css`, validado via Playwright em viewport `390×844` |
| **RNF07** | **Confiabilidade de Respostas JSON** | Endpoints `/api/*` devem retornar exclusivamente respostas JSON estruturadas (inclusive em erros `400`, `401`, `403`, `404`, `409`, `415`, `422`, `429` e `500`), nunca páginas HTML inesperadas. | Handlers globais de `HTTPException` e `ServiceError` em `backend/app_factory.py` |
| **RNF08** | **Privacidade (LGPD)** | Coleta mínima de dados acadêmicos (sem CPF ou telefone), isolamento de dados entre usuários e monitores, e ausência de segredos versionados no repositório Git. | Verificação com `gitleaks` (0 vazamentos no histórico) e `.env.example` |
| **RNF09** | **Portabilidade e Contingência** | Execução reproduzível via Python + PostgreSQL nativo ou Docker Compose, com script de população offline (`seed_demo_offline.py`) que se recusa a rodar em ambiente de produção (`JWT_COOKIE_SECURE=True`). | `README.md`, `backend/docker-compose.yml`, `backend/scripts/seed_demo_offline.py` |
| **RNF10** | **Manutenibilidade e Testabilidade** | Código modularizado por domínio (`auth`, `offerings`, `slots`, `schedules`, `prefs`) com lint estático (`ruff`), testes unitários (`node --test`), testes de integração/segurança/propriedades (`pytest` + `hypothesis`) e E2E (`Playwright`). | `backend/api/`, `backend/tests/`, `tests/` |

---

## 5. Regras de Negócio (RN)

| ID | Regra de Negócio | Onde é Garantida |
| --- | --- | --- |
| **RN01** | **Duração e faixas fixas de atendimento:** todo horário publicado tem duração fixa de **40 minutos** em uma das quatro faixas válidas: `14:00 - 14:40`, `15:00 - 15:40`, `16:30 - 17:10` ou `18:30 - 19:10`. | `TIME_BANDS` e `SLOT_DURATION_MINUTES` em `backend/api/common.py` e `SlotService.publish()` |
| **RN02** | **Capacidade e janela de publicação:** um horário deve ter entre **1 e 15 vagas**, data futura (até **365 dias** à frente) e não pode duplicar outro horário ativo da mesma disciplina na mesma data e hora inicial. | `ck_slots_capacity`, índice parcial `uq_slots_offering_date_start` e `SlotService.publish()` |
| **RN03** | **Bloqueio de superlotação (overbooking):** o número de agendamentos com status `Confirmado` em um horário nunca pode exceder `slots.capacity`. | `ScheduleService._lock_slot()` (`FOR UPDATE`) + `_ensure_bookable()` |
| **RN04** | **Bloqueio de choque de horário:** um estudante não pode possuir dois agendamentos `Confirmado` na mesma data e hora inicial, mesmo em disciplinas diferentes. | `ScheduleService._lock_user_bookings()` (`pg_advisory_xact_lock`) + `_has_conflict()` |
| **RN05** | **Limite de agendamentos ativos:** um usuário pode manter no máximo **4 agendamentos futuros com status `Confirmado`** simultaneamente. | `MAX_ACTIVE_BOOKINGS = 4` em `ScheduleService._active_future_count()` |
| **RN06** | **Proibição de autoagendamento do monitor:** um monitor não pode reservar vaga em horários da própria disciplina (`slot.offering_id == user.offering_id`), mas pode agendar monitorias de outras disciplinas como estudante. | `ScheduleService.create()` e `ScheduleService.reschedule()` |
| **RN07** | **Autorização docente por disciplina:** cadastro como monitor e publicação de horários exigem o código privado da disciplina específica, validado contra `offerings.professor_code_hash` (`bcrypt`). | `AuthService.register()`, `AuthService.complete_google_registration()` e `SlotService.publish()` |
| **RN08** | **Preservação de protocolo no reagendamento:** reagendar altera o `slot_id` do agendamento mantendo o mesmo número de protocolo (`#MON-AAAA-NNN`), somente enquanto o agendamento estiver `Confirmado` e o horário atual ainda for futuro. | `ScheduleService.reschedule()` |
| **RN09** | **Proteção de histórico em horários passados e exclusão de slots:** não é permitido cancelar/reagendar um horário que já ocorreu, nem excluir um horário que possua agendamentos `Confirmado`. A exclusão de horários usa *soft delete* (`deleted_at`) para preservar o histórico de atendimentos concluídos/cancelados. | `ScheduleService.change_status()`, `ScheduleService.reschedule()` e `SlotService.delete()` |
| **RN10** | **Máquina de estados de status:** apenas o titular do agendamento pode transitar `Confirmado ↔ Cancelado`; apenas o monitor da disciplina do agendamento pode transitar `Confirmado ↔ Concluído`. | `OWNER_TRANSITIONS` e `MONITOR_TRANSITIONS` em `backend/api/schedules/services.py` |
| **RN11** | **Unicidade de identidade e proteção OAuth:** `ra` (matrícula, 5 a 12 dígitos) e `email` são únicos no sistema; login via Google com `email_verified = true` não vincula automaticamente a uma conta pré-existente apenas com senha sem vínculo Google, evitando sequestro de conta pré-cadastro (*pre-hijacking*, HTTP `409`). | `users.ra`, `users.email`, `uq_users_google_sub` e `AuthService.authenticate_google()` |
| **RN12** | **Integridade de dados de entrada:** descrições de dúvida exigem entre 4 e 180 caracteres; entradas textuais descartam bytes NUL e caracteres de controle ASCII; paginação aceita apenas inteiros ASCII dentro de limites seguros (`limit ≤ 200`, `offset ≤ 100.000`). | `clean_text()`, `parse_pagination()` em `backend/api/common.py` e `ScheduleService._validate_topic()` |

---

## 6. Casos de Uso Principais

### UC01 — Agendar Monitoria em 3 Etapas
- **Ator principal:** Estudante (ou Monitor agendando outra disciplina).
- **Pré-condição:** Usuário autenticado e existência de ao menos um horário futuro com vaga disponível.
- **Fluxo principal:**
  1. Usuário filtra ou busca uma disciplina na Etapa 1 e a seleciona.
  2. Sistema carrega os horários futuros da disciplina (`GET /api/slots?offering_id=...`) e destaca os dias disponíveis no calendário da Etapa 2.
  3. Usuário escolhe data e faixa horária e avança para a Etapa 3.
  4. Usuário informa a dúvida (4–180 caracteres), revisa os dados no modal de confirmação e confirma.
  5. Backend adquire trava do usuário e trava da linha do horário, valida regras RN03–RN06, gera o protocolo via `booking_protocol_seq`, grava o agendamento e retorna HTTP `201`.
  6. Interface exibe o comprovante com protocolo e opções de copiar ou baixar `.ics`.
- **Fluxos alternativos / exceção:**
  - *E1 — Última vaga ocupada por outro aluno:* backend retorna HTTP `409`; interface informa o ocorrido e atualiza os horários disponíveis.
  - *E2 — Choque de horário ou limite de 4 ativos atingido:* backend retorna HTTP `409` com mensagem específica orientando o usuário.

### UC02 — Cancelar ou Reagendar Atendimento
- **Ator principal:** Estudante (titular do agendamento).
- **Pré-condição:** Agendamento com status `Confirmado` em horário futuro.
- **Fluxo principal (Cancelamento):**
  1. Em *Meus Agendamentos*, o usuário clica em *Cancelar* e confirma no diálogo.
  2. API executa `PATCH /api/schedules/:id/status` com `{ status: "Cancelado" }`, liberando a vaga imediatamente.
  3. Interface exibe toast com botão *Desfazer*; ao clicar, envia `PATCH /api/schedules/:id/status` de volta para `Confirmado` (revalidando vaga e choque de horário).
- **Fluxo principal (Reagendamento):**
  1. Usuário clica em *Reagendar* e escolhe um novo horário futuro disponível da mesma disciplina.
  2. API executa `PATCH /api/schedules/:id/slot`, trava o usuário e os dois horários (em ordem crescente de `slot_id` para evitar deadlock), valida vaga/choque no destino e atualiza `slot_id` mantendo o mesmo protocolo.

### UC03 — Publicar Horário e Concluir Atendimento (Monitor)
- **Ator principal:** Monitor(a) vinculado à disciplina.
- **Pré-condição:** Usuário autenticado com `role = 'monitor'` e posse do código docente da disciplina.
- **Fluxo principal:**
  1. Monitor abre o *Painel do Monitor*, informa data, faixa horária, capacidade (1–15) e código docente.
  2. Backend libera a conexão antes do `bcrypt` para não segurar pool, valida o hash do código docente e insere o horário (`POST /api/slots`, HTTP `201`).
  3. Após o atendimento ocorrer, o monitor marca o agendamento do aluno como `Concluído` (`PATCH /api/schedules/:id/status`), podendo desfazer caso clique por engano.

### UC04 — Autenticação com Matrícula/E-mail ou Google
- **Ator principal:** Visitante.
- **Fluxo principal (Credenciais):** usuário informa matrícula ou e-mail e senha → API valida rate limit, `Origin`, `Content-Type` e hash `bcrypt` (com comparação constante de tempo via hash fictício se o usuário não existir) → emite cookies `HttpOnly` JWT + CSRF.
- **Fluxo alternativo (Google OAuth 2.0):** navegador obtém ID Token via GIS → API valida assinatura com certificados públicos em cache → se a conta já possui `google_sub`, autentica imediatamente; se for primeiro acesso, gera token assinado de onboarding (validade 10 min) para completar matrícula e perfil.

---

## 7. Modelagem de Dados (DER)

O banco relacional PostgreSQL 17 é versionado por 5 migrations Alembic (`backend/migrations/versions/`) e espelhado em `backend/models.py`:

```mermaid
erDiagram
    OFFERINGS ||--o{ USERS : "vincula monitor (offering_id)"
    OFFERINGS ||--o{ SLOTS : "oferece horarios"
    USERS ||--o{ SLOTS : "publica (created_by)"
    USERS ||--o{ BOOKINGS : "agenda (student_id)"
    SLOTS ||--o{ BOOKINGS : "recebe reservas (slot_id)"

    OFFERINGS {
        varchar id PK
        varchar subject
        varchar short_subject
        varchar title
        varchar mode
        varchar location
        varchar short_location
        varchar professor_code_hash
    }

    USERS {
        int id PK
        varchar role "student | monitor"
        varchar name
        varchar ra UK "5..12 digitos"
        varchar email UK
        varchar password_hash
        varchar course
        varchar offering_id FK
        varchar google_sub UK
        varchar avatar_url
        jsonb preferences
        timestamptz preferences_updated_at
        int token_version "revogacao JWT"
        timestamptz created_at
    }

    SLOTS {
        int id PK
        varchar offering_id FK
        int created_by FK
        date date
        time start_time
        time end_time
        int capacity "1..15"
        timestamptz deleted_at "soft delete"
        timestamptz created_at
    }

    BOOKINGS {
        int id PK
        varchar protocol UK "#MON-AAAA-NNN"
        int student_id FK
        int slot_id FK
        varchar topic "4..180 chars"
        varchar status "Confirmado | Concluido | Cancelado"
        timestamptz created_at
    }
```

---

## 8. Aplicação da Lógica de Programação e Matriz de Rastreabilidade

Para facilitar a avaliação do critério de **aplicação correta da lógica na linguagem de programação**, abaixo estão as principais estruturas lógicas construídas em **Python (backend)** e **JavaScript (frontend)** e sua ligação direta com os requisitos e testes automatizados.

### 8.1 Principais Estruturas Lógicas no Backend (Python 3.12 + SQL)
1. **Validação estruturada por acumulação de erros (`dict[str, str]`):** em vez de falhar apenas no primeiro campo incorreto, rotinas como `AuthService.register()`, `SlotService.publish()` e `ScheduleService.create()` avaliam todos os campos, acumulam mensagens por chave e lançam `ServiceError(..., 422, errors)` — permitindo ao frontend destacar exatamente cada campo inválido.
2. **Prevenção de condições de corrida e deadlock:** operações de escrita em reservas (`create`, `reschedule`, `change_status`) aplicam uma **ordem global fixa de travas** (`pg_advisory_xact_lock(user)` → trava da reserva → `SELECT ... FOR UPDATE` nos slots em ordem crescente de ID no reagendamento), eliminando tanto overbooking quanto deadlocks entre transações concorrentes.
3. **Máquina de estados com conjuntos (`set`):** as transições válidas de status são representadas por pares `(atual, novo)` em `OWNER_TRANSITIONS` e `MONITOR_TRANSITIONS` (`backend/api/schedules/services.py`), garantindo que nenhuma combinação ilegal ou perfil não autorizado altere o ciclo de vida de um agendamento.
4. **Rate limiter com janela deslizante (`deque` + `threading.Lock`):** implementado em `_RateLimiter` (`backend/api/common.py`) usando filas duplas de timestamps monotônicos e limite máximo de buckets (`4096`), protegendo rotas de autenticação contra força bruta sem crescimento ilimitado de memória.
5. **Consultas SQL com CTEs e predicados SARGáveis:** `SlotService.list_slots()` e `OfferingService.list_offerings()` separam a filtragem de datas com índice parcial (`s.date >= :today AND (s.date + s.start_time) > :now`) da agregação de vagas ocupadas, evitando consultas `N+1` e reduzindo leituras de páginas no PostgreSQL.
6. **Decorador transacional (`@transactional`):** encapsula `commit()` e `rollback()` em `backend/api/common.py`, garantindo atomicidade nas operações de escrita sem duplicar blocos `try/except` em cada serviço.

### 8.2 Principais Estruturas Lógicas no Frontend (JavaScript ES6+)
1. **Gerenciamento centralizado de estado (`state`):** mantém sessão, disciplinas, horários, agendamentos, etapa ativa e preferências sincronizadas, evitando requisições redundantes (ex.: pulando `GET /auth/me` duplicado quando a sessão já acabou de ser obtida no login).
2. **Construção algorítmica do calendário mensal e grade semanal:** calcula dias do mês, alinhamento de semana, agrupamento de horários por data e contagem de vagas restantes, bloqueando visual e semanticamente datas passadas ou lotadas.
3. **Filtragem combinada e normalização textual:** busca por texto normalizado (ignorando acentos e maiúsculas/minúsculas) combinada com filtro de modalidade (`Todas`, `Presencial`, `Online`) em tempo real.
4. **Segurança e exportação de dados no cliente:** `api.js` gerencia cookies `credentials: "include"`, cabeçalho `X-CSRF-TOKEN` em memória, timeout de 15s (`AbortController`) e validação de `Content-Type` JSON; `escapeIcsText()` em `app.js` implementa escape RFC 5545 para geração de arquivos `.ics`.

### 8.3 Matriz de Rastreabilidade (Requisitos ↔ Código ↔ Testes)

| Requisitos / Regras | Implementação Principal | Cobertura de Testes Automatizados |
| --- | --- | --- |
| **RF01, RF13, RN07, RN11, RNF01** | `backend/api/auth/routes.py`, `backend/api/auth/services.py` | `test_backend.py` (cadastro, login, logout), `test_security_and_regressions.py` (revogação JWT pós-logout, senha < 8, Login CSRF, rate limit `429`) |
| **RF07, RN11** | `AuthService.authenticate_google()`, `AuthService.complete_google_registration()`, `_CachedGoogleRequest` | `test_backend.py` (fluxo Google + onboarding), `test_security_and_regressions.py` (bloqueio de pre-hijacking `409` e `email_verified=False`) |
| **RF02, RN01, RNF04** | `backend/api/offerings/services.py`, `backend/api/slots/services.py`, `app.js` | `test_backend.py` (listagem de disciplinas/slots), `tests/e2e.rc1.cjs` (busca, filtros, grade semanal) |
| **RF03, RF04, RF05, RN03–RN06, RN08–RN10, RNF03** | `backend/api/schedules/routes.py`, `backend/api/schedules/services.py`, `app.js` | `test_backend.py` (agendar, conflito, lotação, reagendar, cancelar/concluir/desfazer), `test_security_and_regressions.py` (teto de 4 ativos, autoagendamento bloqueado, horário passado, corrida concorrente) |
| **RF06, RF08, RN01, RN02, RN07, RN09** | `backend/api/slots/routes.py`, `SlotService.publish()`, `SlotService.delete()`, `ScheduleService.list_for_monitor()` | `test_backend.py` (publicação com código docente, isolamento entre monitores, exclusão com/sem confirmados), `tests/frontend.e2e.cjs` |
| **RF09, RF10, RF11, RF14, RNF05, RNF06** | `backend/api/prefs/`, `app.js`, `styles.css`, `mobile.css`, `index.html` | `test_backend.py` (`/api/prefs`), `tests/e2e.rc1.cjs` (temas, F5, teclado, acessibilidade, mobile `0px` overflow) |
| **RF12, RNF08** | `AuthService.delete_account()`, exportação JSON em `app.js`, `.env.example` | `test_backend.py` (exclusão de conta), `gitleaks` (0 segredos no histórico) |
| **RN12, RNF02, RNF07** | `backend/api/common.py`, `backend/app_factory.py`, `api.js` | `test_security_and_regressions.py` (3 testes Hypothesis PBT para `clean_text` e `parse_pagination`, headers de segurança, JSON em erros), `tests/api.test.cjs` (5/5) |
