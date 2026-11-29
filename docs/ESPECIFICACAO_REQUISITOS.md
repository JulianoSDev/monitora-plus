# Documento de Requisitos e Especificação Técnica - Monitora+

## 6.1 Identificação do Projeto

- **Sistema:** Monitora+ (Sistema de Agendamento de Monitorias Acadêmicas)
- **Instituição:** Centro Universitário Santo Agostinho (UNIFSA)
- **Curso / Período / Turma:** Bacharelado em Engenharia de Software - 1º Período - Turma 28M1A
- **Disciplina:** Introdução à Engenharia de Software (Prof. Francisco Canindé) - Atividade Avaliativa Integradora (3ª Avaliação)
- **Integrantes e Contribuições:**
  - **Juliano Sávio:** Desenvolvimento do frontend (HTML/CSS/JS) e do backend (Python/Flask), integração com o banco PostgreSQL, publicação e testes.
  - **Davi:** Levantamento e escrita dos requisitos funcionais, não funcionais e regras de negócio.
  - **Augusto:** Modelagem das tabelas do banco de dados, regras de validação de vagas/horários e revisão dos fluxos.
  - **Allan:** Avaliação heurística de interface (IHC), roteiro de testes de usabilidade e revisão de privacidade (LGPD).
- **Data / Versão:** 28/11/2026 - Versão 1.0

---

## 6.2 Descrição do Problema

Atualmente, a marcação de monitorias acadêmicas costuma ser feita por mensagens em grupos de WhatsApp, conversas presenciais nos corredores ou planilhas compartilhadas. Esse processo traz dificuldades para três grupos:

- **Estudantes:** demoram para descobrir quais disciplinas têm monitoria, não sabem se ainda há vaga disponível naquele dia e, às vezes, marcam dois compromissos no mesmo horário.
- **Monitores:** recebem mensagens fora de horário, não sabem com antecedência qual assunto o aluno quer revisar e perdem tempo organizando listas manualmente.
- **Coordenação e professores:** não têm controle sobre quem está publicando horários em nome da disciplina nem um histórico organizado dos atendimentos realizados.

O **Monitora+** foi desenvolvido para resolver esse cenário por meio de um sistema web simples, onde monitores autorizados pelo professor publicam seus horários disponíveis e estudantes agendam o atendimento em três passos, com controle automático de vagas e geração de comprovante.

---

## 6.3 Objetivos

### Objetivo Geral
Organizar o agendamento e o controle de monitorias acadêmicas em um sistema web acessível pelo computador e pelo celular, evitando desencontros de horário, salas lotadas e cadastros sem autorização do professor.

### Objetivos Específicos
1. Permitir que os alunos consultem rapidamente as disciplinas do semestre, os monitores responsáveis, o local/modalidade (`Presencial` ou `Online`) e a quantidade de vagas livres em lista ou grade semanal.
2. Validar as reservas no servidor e no banco de dados para impedir agendamentos em horários lotados, choques de horário do mesmo aluno e excesso de reservas ativas.
3. Restringir a criação e a exclusão de horários apenas ao monitor da respectiva disciplina, exigindo o código fornecido pelo professor responsável.
4. Fornecer ao estudante um comprovante com número de protocolo (`#MON-AAAA-NNN`), opção de salvar na agenda (`.ics`), reagendamento e cancelamento.
5. Incluir recursos de acessibilidade (alto contraste, ajuste de fonte, filtros para daltonismo, navegação por teclado e VLibras) e opções de privacidade previstas na LGPD (exportar dados e excluir conta).

---

## 6.4 Público-Alvo e Interessados

| Perfil / Interessado | Descrição | O que faz no sistema |
| --- | --- | --- |
| **Estudante (`student`)** | Aluno matriculado no curso, autenticado por matrícula/e-mail e senha ou conta Google. | Consulta disciplinas e horários futuros, agenda até 4 monitorias ativas ao mesmo tempo, baixa arquivo `.ics`, reagenda ou cancela seus horários, ajusta preferências de leitura/acessibilidade, exporta seus dados em JSON e pode excluir a própria conta. |
| **Monitor (`monitor`)** | Aluno selecionado para monitoria e vinculado a uma disciplina com o código do professor. | Possui as mesmas funções de estudante para agendar monitorias de outras matérias e acessa o Painel do Monitor da sua disciplina para publicar horários, remover horários sem alunos confirmados, ver as dúvidas enviadas e marcar atendimentos como concluídos. |
| **Coordenação e Professores** | Docentes responsáveis pelas disciplinas e coordenação do curso. | Definem as disciplinas ofertadas e repassam o código de autorização (`professor_code`) aos monitores selecionados, garantindo que apenas o monitor oficial publique horários na matéria. |
| **Visitante (não logado)** | Usuário que abriu o site mas ainda não entrou na conta. | Acessa a tela inicial de login e cadastro, podendo entrar com matrícula/e-mail ou Google. |

---

## 6.5 Requisitos Funcionais (RF)

*(Os requisitos RF01 a RF06 correspondem diretamente aos fluxos avaliados no Relatório de IHC.)*

| ID | Requisito Funcional | Prioridade | Critério de Aceitação (Como verificar) |
| --- | --- | --- | --- |
| **RF01** | **Cadastro e login por matrícula ou e-mail** | Alta | O usuário consegue criar conta como Estudante (informando turma) ou Monitor (informando disciplina e código do professor) e entrar com matrícula/e-mail e senha. Se errar algum campo, a mensagem aparece logo abaixo do campo correspondente. |
| **RF02** | **Consulta de disciplinas e horários disponíveis** | Alta | Após entrar, o usuário visualiza as 6 disciplinas do período, podendo buscar por nome, filtrar por modalidade (`Todas`, `Presencial`, `Online`), alternar entre Lista e Grade Semanal e ver no calendário apenas os dias futuros com vagas. |
| **RF03** | **Solicitação de atendimento** | Alta | Ao escolher disciplina, data e horário com vaga e descrever a dúvida (entre 4 e 180 caracteres), o sistema mostra um resumo para confirmação e gera o comprovante com protocolo único (`#MON-2026-XXX`). |
| **RF04** | **Consulta e reagendamento de atendimentos** | Alta | Na aba *Meus Agendamentos*, o aluno vê suas reservas separadas por status (`Confirmado`, `Concluído`, `Cancelado`) e pode reagendar um horário confirmado para outra data disponível mantendo o mesmo número de protocolo. |
| **RF05** | **Cancelamento e conclusão com opção de desfazer** | Alta | O aluno pode cancelar um agendamento confirmado (liberando a vaga) e o monitor pode marcar o atendimento como concluído. Nos dois casos, aparece um aviso com o botão *Desfazer* por alguns segundos. |
| **RF06** | **Publicação e exclusão de horários pelo monitor** | Alta | No *Painel do Monitor*, o monitor publica novos horários de 40 minutos para sua disciplina (informando data futura, faixa de horário, limite de 1 a 15 vagas e código do professor) e pode excluir horários que ainda não tenham alunos confirmados. |
| **RF07** | **Login com conta Google (OAuth 2.0)** | Alta | O usuário pode entrar clicando no botão do Google. No primeiro acesso, o sistema pede apenas a matrícula e o perfil (Estudante ou Monitor) para concluir o cadastro. |
| **RF08** | **Isolamento do Painel do Monitor por disciplina** | Alta | Um monitor logado visualiza no painel apenas os agendamentos e horários da disciplina à qual está vinculado, sem acesso aos dados de outras matérias. |
| **RF09** | **Download de lembrete para agenda (`.ics`)** | Média | No comprovante e na lista de agendamentos, o botão `.ics` baixa um arquivo de evento que pode ser aberto no Google Agenda, Outlook ou calendário do celular. |
| **RF10** | **Configurações de aparência e acessibilidade** | Alta | Pelo botão de engrenagem ou atalho `Alt + ,`, o usuário pode trocar o tema (Claro, Escuro, Alto Contraste), ajustar o tamanho da letra, ativar filtro para daltonismo, espaçamento para dislexia, guia de leitura, leitura em voz alta e VLibras. |
| **RF11** | **Salvamento das preferências na conta** | Média | As alterações feitas nas configurações ficam salvas na conta do usuário no banco de dados e continuam aplicadas após atualizar a página (`F5`). |
| **RF12** | **Exportação de dados e exclusão de conta (LGPD)** | Alta | Na aba *Conta e LGPD* das configurações, o usuário pode baixar seus dados em formato JSON ou excluir sua conta e agendamentos mediante confirmação. |
| **RF13** | **Encerramento de sessão (Logout)** | Alta | Ao clicar em *Sair*, a sessão é encerrada no navegador e o token de acesso é invalidado no servidor. |
| **RF14** | **Ajuda rápida (FAQ)** | Média | O menu do perfil conta com uma janela de dúvidas frequentes explicando como agendar, reagendar, cancelar e usar o perfil de monitor. |

---

## 6.6 Requisitos Não Funcionais (RNF)

| ID | Categoria | Descrição | Como verificar |
| --- | --- | --- | --- |
| **RNF01** | **Segurança** | As senhas e códigos de professores devem ser salvos com hash `bcrypt` (senha com no mínimo 8 caracteres). A sessão deve usar cookie `HttpOnly` e cabeçalho `X-CSRF-TOKEN` nas rotas de alteração. | Conferir no banco (`users.password_hash` e `offerings.professor_code_hash`) e nos testes automatizados (`test_security_and_regressions.py`). |
| **RNF02** | **Segurança** | Todas as consultas SQL devem usar parâmetros preparados para evitar SQL Injection, e os dados exibidos na tela devem ser escapados para evitar XSS. Rotas de login possuem limite de tentativas por minuto. | Inspecionar os arquivos `services.py` (uso de `sqlalchemy.text` com parâmetros) e validar o retorno `429` após tentativas repetidas de login. |
| **RNF03** | **Confiabilidade** | Quando dois alunos tentarem reservar a última vaga ao mesmo tempo, o banco deve travar a linha do horário durante a confirmação para impedir que a capacidade seja ultrapassada. | Executar o teste de concorrência em `backend/tests/test_backend.py`, verificando que apenas uma reserva recebe `201` e a outra recebe `409`. |
| **RNF04** | **Desempenho** | A listagem de disciplinas, horários e agendamentos deve responder em menos de 1,5 segundo em uso normal, mesmo rodando em um servidor compacto de 1 GB de RAM. | Testar a navegação e o recarregamento (`F5`) na aplicação publicada e verificar os índices criados no PostgreSQL. |
| **RNF05** | **Acessibilidade** | A interface deve permitir navegação por teclado (`Tab`, `Enter`, `ESC`, `/`, `Alt + ,`), manter contraste legível (incluindo modo Alto Contraste) e oferecer suporte a leitores de tela e VLibras. | Navegar pelo sistema usando apenas o teclado e testar as opções da janela de Configurações. |
| **RNF06** | **Usabilidade e Responsividade** | O layout deve se adaptar a telas de computador e de celular (a partir de 390px de largura), sem barra de rolagem horizontal e com barra de navegação inferior no smartphone. | Abrir o sistema no celular ou no modo responsivo do navegador (`390x844`) e percorrer as 3 etapas do agendamento. |
| **RNF07** | **Privacidade (LGPD)** | O sistema deve coletar apenas os dados acadêmicos necessários (nome, matrícula, e-mail e turma/disciplina), sem pedir CPF, endereço ou telefone, permitindo exportar e apagar a conta. | Verificar os formulários de cadastro e a aba *Conta e LGPD* nas configurações. |
| **RNF08** | **Padronização da API** | Todas as respostas da API (`/api/*`), inclusive mensagens de erro (`400`, `401`, `403`, `404`, `409`, `422`, `429`, `500`), devem ser retornadas em formato JSON. | Conferir o tratamento de erros em `backend/app_factory.py` e nos testes da API. |

---

## 6.7 Regras de Negócio (RN)

- **RN01 - Faixas e duração fixa:** cada sessão de monitoria dura 40 minutos e pode ser publicada em uma das quatro faixas do turno: `14:00 - 14:40`, `15:00 - 15:40`, `16:30 - 17:10` ou `18:30 - 19:10`.
- **RN02 - Limite de vagas e antecedência da publicação:** cada horário publicado pelo monitor deve ter entre 1 e 15 vagas, em data futura (até 365 dias à frente), sem duplicar outro horário ativo da mesma disciplina no mesmo dia e hora.
- **RN03 - Proibição de horário lotado:** um horário não pode receber mais agendamentos `Confirmado` do que a capacidade definida para ele.
- **RN04 - Bloqueio de choque de horário:** o mesmo estudante não pode ter duas monitorias confirmadas na mesma data e faixa de horário, mesmo em disciplinas diferentes.
- **RN05 - Limite de 4 agendamentos ativos:** cada estudante pode manter no máximo 4 agendamentos futuros com status `Confirmado` ao mesmo tempo.
- **RN06 - Monitor não agenda na própria disciplina:** um usuário com perfil de monitor pode agendar monitoria como aluno em outras matérias, mas é impedido de reservar vaga na disciplina em que ele mesmo é monitor.
- **RN07 - Código do professor por disciplina:** para criar conta como monitor ou publicar um novo horário na agenda, é obrigatório informar o código privado da disciplina repassado pelo professor.
- **RN08 - Manutenção do protocolo no reagendamento:** ao reagendar uma monitoria, o sistema troca o horário reservado mantendo o mesmo número de protocolo (`#MON-AAAA-NNN`).
- **RN09 - Proteção de horários passados e exclusão de horários:** não é permitido cancelar ou reagendar um atendimento cujo horário já passou, nem excluir do painel um horário que já tenha alunos confirmados.
- **RN10 - Permissão para mudar status:** somente o aluno dono da reserva pode cancelar ou desfazer o cancelamento (`Confirmado <-> Cancelado`), e somente o monitor daquela disciplina pode marcar o atendimento como concluído (`Confirmado <-> Concluído`).
- **RN11 - Matrícula e e-mail únicos:** não é permitido cadastrar duas contas com a mesma matrícula (5 a 12 dígitos) ou com o mesmo e-mail.

---

## 6.8 Premissas, Restrições, Escopo Futuro e Dúvidas

### Premissas
- **P01:** Cada monitor atende uma disciplina específica no semestre e recebe o código de autorização diretamente do docente responsável.
- **P02:** Os estudantes utilizam seu número de matrícula (5 a 12 dígitos) e e-mail ou conta Google para identificação.
- **P03:** As disciplinas cadastradas na versão atual correspondem à grade do 1º período de Engenharia de Software da UNIFSA (Algoritmos, Arquitetura de Computadores, IHC, Introdução à Engenharia de Software, Língua Inglesa e Matemática Discreta).

### Restrições e Funcionalidades Fora do Escopo Atual (Trabalhos Futuros)
Durante o levantamento de requisitos pela equipe, foram discutidas funcionalidades adicionais comuns em portais acadêmicos maiores. Para manter o sistema simples, coerente e funcional dentro do prazo da avaliação integradora, os itens abaixo ficaram registrados como **evoluções futuras (fora do escopo desta versão)**:
- **R01 - Integração com o portal Gennera:** a tela de login já possui o botão e o aviso do Gennera, mas a autenticação real depende de liberação de credenciais pela TI da instituição.
- **R02 - Lista de espera automática:** nesta versão, horários sem vagas ficam marcados como esgotados; uma fila de espera automática para avisar alunos em caso de desistência fica como melhoria futura.
- **R03 - Check-in por QR Code/PIN e bloqueio automático por faltas:** a presença hoje é confirmada pelo monitor no botão *Concluir* do painel, sem exigência de leitura de QR Code em sala.
- **R04 - Avaliação por estrelas e emissão de certificados PDF (ACC):** o foco atual é o agendamento e o controle de atendimento; geração de certificados de horas complementares e notas de 1 a 5 estrelas para monitores ficam para versões seguintes.
- **R05 - Notificações externas (e-mail/WhatsApp) e criação automática de salas no Meet/Zoom:** o sistema gera o arquivo `.ics` para o aluno salvar o lembrete na agenda e informa o local/sala cadastrada, sem disparo externo de mensagens.

### Dúvidas a Esclarecer com a Coordenação
- **D01:** Deve existir um prazo mínimo antes do início da monitoria (por exemplo, 1 ou 2 horas) para bloquear o cancelamento pelo aluno?
- **D02:** Caso uma disciplina passe a ter dois monitores atendendo em salas separadas no mesmo horário, os horários devem ser separados por nome do monitor?
- **D03:** A coordenação prefere um relatório mensal simples em planilha (CSV) com a contagem de atendimentos concluídos por monitor?

---

## 6.9 Relação dos Requisitos com o Protótipo

| Requisitos | Onde aparecem no sistema | Como funcionam na prática |
| --- | --- | --- |
| **RF01, RF07, RF13** | **Tela de Login e Cadastro** (formulários *Entrar*, *Criar conta* e botão *Google*) e opção *Sair* no menu | Valida matrícula, e-mail, senha e código do professor, inicia a sessão e encerra o acesso no logout. |
| **RF02** | **Tela Início**, **Passo 1** (*Lista* e *Grade Semanal* com busca e filtros) e **Passo 2** (*Calendário* e horários do dia) | Mostra as 6 disciplinas e carrega do banco apenas os horários futuros com a contagem atualizada de vagas. |
| **RF03, RF09** | **Passo 3 (Confirmar atendimento)**, janela de revisão e tela de **Monitoria confirmada** | Recebe o resumo da dúvida, confirma a vaga, mostra o protocolo `#MON-2026-XXX` e libera o download do arquivo `.ics`. |
| **RF04, RF05** | Aba **Meus Agendamentos** | Lista os agendamentos do aluno, permite filtrar por status, reagendar para outro horário livre ou cancelar com opção de *Desfazer*. |
| **RF06, RF08** | Aba **Painel do Monitor** | Visível apenas para contas de monitor; exibe os alunos agendados da disciplina (com botão *Concluir*) e o formulário para publicar novos horários. |
| **RF10, RF11, RF12, RF14** | Janela de **Configurações** (`Alt + ,`) e janela de **Ajuda rápida (FAQ)** | Reúne troca de tema, ajustes de acessibilidade salvos na conta, exportação de dados em JSON e exclusão de conta. |

---

## 7. Modelagem do Banco de Dados e Estrutura Lógica

### 7.1 Tabelas do Banco de Dados (PostgreSQL 17)
O banco possui quatro tabelas principais gerenciadas por migrations Alembic (`backend/migrations/` e `backend/models.py`):

```mermaid
erDiagram
    OFFERINGS ||--o{ USERS : "offering_id (monitor)"
    OFFERINGS ||--o{ SLOTS : "offering_id"
    USERS ||--o{ SLOTS : "created_by"
    USERS ||--o{ BOOKINGS : "student_id"
    SLOTS ||--o{ BOOKINGS : "slot_id"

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
        varchar role
        varchar name
        varchar ra UK
        varchar email UK
        varchar password_hash
        varchar course
        varchar offering_id FK
        varchar google_sub UK
        jsonb preferences
        int token_version
        timestamptz created_at
    }

    SLOTS {
        int id PK
        varchar offering_id FK
        int created_by FK
        date date
        time start_time
        time end_time
        int capacity
        timestamptz deleted_at
    }

    BOOKINGS {
        int id PK
        varchar protocol UK
        int student_id FK
        int slot_id FK
        varchar topic
        varchar status
        timestamptz created_at
    }
```

### 7.2 Aplicação da Lógica de Programação no Projeto
- **No Backend (`Python 3.12 / Flask`):**
  - *Validação de formulários (`dict`):* as funções de cadastro (`AuthService.register`), publicação de horários (`SlotService.publish`) e agendamento (`ScheduleService.create`) validam todos os campos recebidos e devolvem um dicionário com os erros por campo (código HTTP `422`), permitindo mostrar ao usuário exatamente o que precisa ser corrigido.
  - *Controle de vagas e choque de horários:* antes de gravar um agendamento ou reagendamento em `backend/api/schedules/services.py`, o sistema trava as reservas do usuário (`pg_advisory_xact_lock`) e a linha do horário (`SELECT ... FOR UPDATE`), verifica se o horário ainda é futuro, conta quantas vagas ocupadas existem (`occupied < capacity`), confere o limite de 4 reservas ativas e checa se já existe outro atendimento confirmado do mesmo aluno na mesma data e hora.
  - *Regras de transição de status (`set`):* as mudanças permitidas são controladas pelos conjuntos `OWNER_TRANSITIONS` (`Confirmado <-> Cancelado`, apenas para o aluno dono) e `MONITOR_TRANSITIONS` (`Confirmado <-> Concluído`, apenas para o monitor da disciplina).
- **No Frontend (`JavaScript`):**
  - *Calendário, grade semanal e filtros (`app.js`):* organiza os horários recebidos da API por data e faixa de horário, monta os dias do mês bloqueando datas sem vagas e filtra a lista de disciplinas em tempo real por texto digitado (ignorando acentos) e por modalidade.
  - *Comunicação com a API (`api.js`):* centraliza as chamadas `fetch` enviando o cookie de sessão, o cabeçalho `X-CSRF-TOKEN` em memória e tratando timeouts e respostas de erro em JSON.

### 7.3 Rastreabilidade (Requisitos -> Código -> Testes)

| Requisitos / Regras | Arquivos Principais | Testes Automatizados |
| --- | --- | --- |
| **RF01, RF07, RF13, RN07, RN11, RNF01** | `backend/api/auth/routes.py`, `backend/api/auth/services.py` | `backend/tests/test_backend.py` e `test_security_and_regressions.py` |
| **RF02, RN01, RNF04** | `backend/api/offerings/services.py`, `backend/api/slots/services.py`, `app.js` | `backend/tests/test_backend.py` e `tests/e2e.rc1.cjs` |
| **RF03, RF04, RF05, RN03 a RN06, RN08 a RN10, RNF03** | `backend/api/schedules/routes.py`, `backend/api/schedules/services.py`, `app.js` | `backend/tests/test_backend.py` e `test_security_and_regressions.py` |
| **RF06, RF08, RN02, RN07, RN09** | `backend/api/slots/routes.py`, `backend/api/slots/services.py` | `backend/tests/test_backend.py` e `tests/frontend.e2e.cjs` |
| **RF09, RF10, RF11, RF12, RF14, RNF05 a RNF07** | `backend/api/prefs/`, `app.js`, `styles.css`, `mobile.css`, `index.html` | `backend/tests/test_backend.py`, `tests/api.test.cjs` e `tests/e2e.rc1.cjs` |
