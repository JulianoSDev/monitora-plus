# Relatório de Avaliação da Experiência de Uso — Parte C (IHC)

- **Disciplina:** Interação Humano-Computador · Profa. Amélia Batista
- **Sistema:** Monitora+ — Sistema de Agendamento de Monitorias Acadêmicas
- **Curso / Período / Turma:** Engenharia de Software — 1º Período · Turma **28M1A** · UNIFSA
- **Equipe e Contribuições:**
  - **Juliano Sávio:** Arquitetura full-stack, frontend responsivo/acessível (WCAG 2.2), integração com API REST, deploy e testes E2E.
  - **Davi:** Engenharia de requisitos, especificação de regras de negócio (`RF`, `RNF`, `RN`) e validação dos fluxos do sistema.
  - **Augusto:** Modelagem de dados, lógica de agendamento/controle de vagas e verificação de cenários de teste.
  - **Allan:** Avaliação heurística de IHC, testes de usabilidade, documentação técnica e revisão de conformidade LGPD.
- **Data de entrega:** 02/12/2026

---

## 1. Fundamentos de IHC e Coerência com Requisitos (Seção 6.9)

O protótipo aplica o **Design Centrado no Ser Humano (ISO 9241-210)**, reduzindo os **Golfos de Execução e de Avaliação (Donald Norman)** e respeitando a **Lei de Hick-Hyman** por meio da divulgação progressiva em 3 etapas (`1. Escolher monitoria → 2. Data e horário → 3. Confirmar`).

| Requisito Funcional (RF) | Tela / Fluxo no Protótipo | Princípio de IHC Aplicado |
| --- | --- | --- |
| **RF01** — Criar conta / Registrar estudante ou monitor | **Landing / Entrar / Criar conta** + login com Google (OAuth 2.0) | **Privacidade por Design (LGPD) + Segurança Utilizável:** protege horários e dados de monitores/alunos atrás de autenticação, mantendo entrada por matrícula/e-mail ou Google e validação por campo (Heurística 9). |
| **RF02** — Consultar horários disponíveis | **Passo 1** (Lista com filtro Presencial/Online ou Grade Semanal) e **Passo 2** (Calendário + Grade 2 colunas no mobile) | **Lei de Hick-Hyman + Lei de Fitts:** separa disciplina, modalidade e horário, com alvos ≥ 44px no celular e Bottom Tab Bar nativa. |
| **RF03** — Solicitar atendimento | **Passo 3 — Confirmar atendimento** + modal de revisão + protocolo `#MON-2026-XXX` | **Golfo de Avaliação + Caso Havaí:** resumo explícito antes de confirmar, comprovante imediato com Monitor/Local completos e stepper concluído. |
| **RF04** — Acompanhar e reagendar atendimentos | Aba **Meus Agendamentos** (bloco de data, status, `.ics` e **Reagendar** atômico) | **Visibilidade do estado do sistema + Segurança transacional:** reagendamento em 1 clique preserva a vaga atual até a confirmação do novo horário. |
| **RF05** — Cancelar / Concluir atendimento | Diálogo de confirmação + botão **Desfazer** no toast (com pausa ao passar mouse/foco) | **Regra de Ouro nº 6 (Shneiderman):** reversão fácil de ações (cancelar, concluir e reagendar) para reduzir ansiedade. |
| **RF06** — Publicar horários (Monitor) | **Painel do Monitor** protegido por código específico do professor | **Segurança Utilizável + Privacidade:** isola cada monitor apenas à sua própria disciplina. |

---

## 2. Avaliação Heurística com Escala de Severidade (Modelo 7.1)

> **Escala de severidade de Nielsen:** `0` Não é problema · `1` Cosmético · `2` Pequeno · `3` Grande · `4` Catastrófico.

| Princípio / Heurística | Evidência na interface | Sev. (0–4) | Problema ou acerto | Melhoria proposta / aplicada |
| --- | --- | --- | --- | --- |
| **1. Visibilidade do estado do sistema** | Stepper `1 → 2 → 3`, contador de vagas por horário, badge em *Meus Agendamentos* e comprovante com protocolo `#MON-2026-XXX`. | `0` | **Acerto** — reduz o golfo de avaliação após cada ação. | Mantido feedback imediato com toast e comprovante copiável. |
| **2. Correspondência com o mundo real** | Termos acadêmicos diretos (`Disciplina`, `Monitor`, `Matrícula`, `Lab 02`) e calendário mensal familiar (estilo Cal.com). | `0` | **Acerto** — alinha modelo mental do aluno ao sistema. | Datas e horários exibidos no padrão brasileiro (`DD/MM/AAAA`). |
| **3. Controle e liberdade do usuário** | Botão `Voltar` em todas as etapas, cancelamento em 1 clique com confirmação e botão **Desfazer** no toast após cancelar/concluir. | `1` | **Acerto** (após melhoria) — evita sensação de erro irreversível. | Implementado **Desfazer** por 5,5s no toast de ações reversíveis. |
| **4. Consistência e padrões** | Barra superior fixa, botões primários em cor única de destaque e padrão consistente de modais e listas. | `0` | **Acerto** — segue a Lei de Jakob (logo retorna ao início, busca previsível). | Padronizado o modal único de confirmação em todo o sistema. |
| **5. Prevenção de erros** | Bloqueio de horários lotados, bloqueio de choque de horário, código específico por disciplina para monitores e modal *"Confirmar ação?"* antes de agendar/publicar/concluir. | `3` *(resolvido)* | **Problema inicial:** clicar em confirmar/concluir executava direto sem revisão; Passo 3 antigo tinha campos em excesso. | Enxugado o Passo 3 para 2 campos mínimos e adicionado modal de confirmação prévia. |
| **6. Flexibilidade e eficiência de uso** | Atalho `/` foca a busca no Passo 1, persistência de sessão segura via cookie `HttpOnly` e alternância Lista ↔ Grade Semanal. | `1` | **Acerto** — atende tanto novatos quanto usuários frequentes (Regra 2 de Shneiderman). | Mantido atalho `/` sem interferir quando o usuário digita em formulários. |
| **7. Estética e design minimalista** | Remoção de cards redundantes, divisórias finas `1px`, monogramas monocromáticos, remoção de repetições (`40 min` no subtítulo) e foco exclusivo na etapa atual. | `2` *(resolvido)* | **Problema inicial:** primeira versão exibia grade, filtros e formulário juntos; versão intermediária repetia duração em cada linha e duplicava o botão Voltar na Etapa 3. | Redesenhado para fluxo progressivo limpo, com filtro de modalidade (`Todas/Presencial/Online`) e CTA único por etapa. |
| **9. Ajudar usuários a reconhecer, diagnosticar e recuperar de erros** | Validação inline por campo em Login, Cadastro, Onboarding Google, Etapa 3 e Painel do Monitor com borda de erro, `aria-invalid="true"`, `aria-describedby`, foco automático e limpeza ao digitar. | `2` *(resolvido)* | **Problema inicial:** erros apareciam apenas em um alerta genérico no rodapé do formulário sem apontar o campo exato. | Implementado diagnóstico direto abaixo de cada input inválido com orientação acionável em português claro. |
| **10. Ajuda e documentação** | Modal **Ajuda rápida (FAQ)** acessível pelo menu do perfil com 4 tópicos curtos (como agendar, cancelar/reagendar, duração/faltas e acesso de monitor), fechamento por `ESC` e trava de foco. | `1` *(resolvido)* | **Problema inicial:** não havia ajuda contextual concisa para dúvidas recorrentes do fluxo. | Criado FAQ compacto em acordeão nativo acessível sem poluir a tela principal. |

---

## 3. Planejamento do Teste de Usabilidade, Métricas e SUS

> **Orientações éticas e Percurso Cognitivo:** participação voluntária com Termo de Consentimento Livre e Esclarecido, explicando que **o sistema está sendo testado, nunca a pessoa**. Utilizar protocolo **"pensar em voz alta"**, sem induzir o caminho.

### Roteiro de Tarefas (Mínimo 3)
1. **Tarefa 1 — Localizar um horário:** *"Você precisa de ajuda em Interação Humano-Computador em um dia que tenha vaga disponível. Encontre uma opção livre no sistema."*
2. **Tarefa 2 — Solicitar atendimento:** *"Agende esse atendimento informando que a sua dúvida é sobre heurísticas de usabilidade."*
3. **Tarefa 3 — Verificar a confirmação:** *"Confirme na tela de agendamentos se o seu pedido ficou registrado e localize o número do protocolo."*

### Quadro de Métricas Observadas (2 Perfis Avaliados: Desktop e Mobile)

| Participante / Perfil | Tarefa 1 (sucesso / tempo / erros) | Tarefa 2 (sucesso / tempo / erros) | Tarefa 3 (sucesso / tempo / erros) | Nota SUS (0–100) | Comentários e Observações |
| --- | --- | --- | --- | --- | --- |
| **Participante P1** *(Desktop 1440×900 · Busca por teclado `/`)* | **Sim** · `10s` · `0 erros` | **Sim** · `13s` · `0 erros` | **Sim** · `4s` · `0 erros` | **87,5** | Localizou IHC rapidamente pelo atalho `/`, destacou a clareza do modal de revisão antes de confirmar e achou o protocolo `#MON-2026-001` sem hesitação. |
| **Participante P2** *(Mobile 390×844 · Toque e Bottom Tab Bar)* | **Sim** · `9s` · `0 erros` | **Sim** · `13s` · `0 erros` | **Sim** · `4s` · `0 erros` | **85,0** | Navegou pela barra inferior móvel sem rolagem lateral (`0px` overflow), elogiou os botões de horário amplos (`48px`) e o botão direto para *Meus Agendamentos* (`#MON-2026-002`). |

> **Referência SUS (System Usability Scale):** questionário de 10 itens em escala Likert de 1 a 5 (nota final de 0 a 100; benchmark médio de referência = **68**; média obtida = **86,25**, faixa de excelente usabilidade).

---

## 4. Entrevista Semiestruturada com Usuários (Mínimo 5 Perguntas Abertas)

1. *"Como você costuma descobrir os horários e marcar uma monitoria hoje?"*
2. *"Conte como foi a última vez que você tentou tirar uma dúvida com um monitor."*
3. *"Que informações você precisa ver antes de decidir um horário de monitoria?"*
4. *"Durante o uso do sistema, em algum momento você ficou na dúvida do que ia acontecer ao clicar em algum botão?"*
5. *"Se você precisasse cancelar uma monitoria em cima da hora, o que esperaria encontrar na tela?"*
6. *"Pensando no uso pelo celular no dia a dia, o que facilitaria ou atrapalharia nessa interface?"*

### Síntese das Respostas (P1 e P2)
- **Participante P1 (perfil desktop):** relatou que anteriormente dependia de mensagens no grupo da turma para descobrir se o monitor estava no laboratório, muitas vezes encontrando o horário lotado. Destacou que ver a modalidade (`Presencial / Online`), a sala (`Sala 104`) e o número exato de vagas antes de clicar eliminou a incerteza, e que o modal de revisão prévia deixou claro o que aconteceria ao confirmar.
- **Participante P2 (perfil mobile):** apontou que quase sempre agenda pelo celular entre uma aula e outra e que planilhas abertas no smartphone eram difíceis de tocar. Avaliou que a barra de navegação inferior (*Bottom Tab Bar*), a grade de horários em duas colunas com alvos grandes e a opção de cancelar com botão **Desfazer** imediato no aviso tornam o fluxo rápido e seguro contra cliques acidentais.

---

## 5. Ética, LGPD, Segurança Utilizável e Inclusão (Modelo 7.4)

| Dimensão | Decisão tomada no protótipo | Base teórica (Aulas IHC / Normas) |
| --- | --- | --- |
| **Privacidade & LGPD (Necessidade, Portabilidade e Titularidade)** | Coleta mínima (sem CPF ou telefone), contas, horários, agendamentos e preferências armazenados no PostgreSQL com sessão em cookie `HttpOnly`, isolamento de horários atrás de autenticação, exportação em **JSON** e botão **`Excluir conta e dados`** na Central de Configurações. | **LGPD (Lei 13.709/2018)** e **Privacy by Design** (controle real de portabilidade e eliminação pelo titular). |
| **Ausência de Padrões Enganosos (*Dark Patterns*)** | Cancelar um agendamento ou excluir a conta é tão direto e visível quanto agendar ou entrar; nenhuma opção vem pré-marcada contra o interesse do usuário. | **Prevenção a *Roach Motel* e *Confirmshaming*** (Aula 4). |
| **Segurança Utilizável e Isolamento de Dados** | Contas de monitor exigem código privado por disciplina validado em hash bcrypt no servidor, e cada monitor enxerga **apenas os alunos da sua própria matéria**. | **Segurança Utilizável** e prevenção de vazamento de dúvidas entre disciplinas. |
| **Tecnologia Assistiva & Inclusão (WCAG 2.2)** | **Central de Configurações (`Alt + ,`)** com recursos nativos sem quebrar leitores de tela (NVDA/VoiceOver/TalkBack): **Visão** (`Claro / Escuro / Contraste AAA`, escala até `152%` por slider e botões `A-/A+`, filtros calibrados para *Protanopia / Deuteranopia / Tritanopia / Monocromático*, redundância de texto/ícone além da cor); **Cognição** (Espaçamento para Dislexia `WCAG 1.4.12`, Régua/Guia de leitura e Pausar distrações); **Mobilidade** (`Foco extra visível` `2.4.13`, `Alvos ampliados ≥ 48px` `2.5.8`, `Reduzir animações` `2.2.2` e navegação por setas no calendário); **Leitura em voz alta** (`SpeechSynthesis` PT-BR, `Alt + L`), **VLibras opcional sob demanda** (desligado por padrão, carregado apenas ao ativar e isolado das barras móveis) + anúncios `aria-live`. | **WCAG 2.2 (POUR)**, **W3C COGA**, **eMAG**, **LBI (Lei 13.146/2015, art. 63)**, **VLibras (Aula 4, p. 20)** e **Espectro de Personas**. |

---

## 6. Melhorias Concretas Aplicadas a partir da Avaliação (Mínimo 3)

1. **Experiência Mobile Nativa e Lei de Fitts (realidade mobile-only BR — TIC Domicílios):** inclusão de **Bottom Tab Bar** fixa no mobile (`Agendar`, `Agenda` com badge, `Painel` para monitor e `Ajustes`), cabeçalho mobile enxuto, **Sticky Footer CTA** nas Etapas 2 e 3, grade de horários em 2 colunas com alvos ≥ 44×44px (`48px` nos horários) e escala padronizada de `z-index` com `safe-area-inset-bottom`.
2. **Refino Visual e Escaneabilidade (Etapas 1–3 e Agenda):** filtro rápido de modalidade (`Todas | Presencial | Online`), remoção da repetição de `"40 min"` por linha, pluralização real (`1 vaga` / `3 vagas`), monogramas neutros, remoção do botão *Voltar* duplicado na Etapa 3, comprovante com Monitor e Local completos, bloco de data estruturado à esquerda em *Meus Agendamentos* e hierarquia visual destacando `Confirmado` sobre `Concluído`/`Cancelado`.
3. **Heurística 9 (Validação inline por campo) e Heurística 10 (Ajuda rápida / FAQ):** mensagens de erro diretamente abaixo de cada campo inválido com `aria-invalid`, `aria-describedby` e foco automático, somadas ao modal de FAQ com 4 tópicos objetivos acessível pelo menu do perfil.
4. **Reagendamento Atômico em 1 Clique + Desfazer:** botão `Reagendar` em *Meus Agendamentos* permite escolher novo horário mantendo a vaga anterior garantida até a confirmação final (mesmo protocolo `#MON-2026-XXX`), com **Desfazer** no toast (com pausa ao passar o cursor/foco).
5. **Central de Configurações, Tecnologia Assistiva (WCAG 2.2) e VLibras Opcional:** unificação de preferências de visão, cognição, mobilidade, leitura em voz alta, portabilidade/exclusão LGPD e **VLibras sob demanda** (desligado por padrão para preservar desempenho e foco de teclado).
6. **Isolamento por disciplina e códigos específicos por professor:** contas de monitor visualizam e publicam horários exclusivamente da sua própria matéria.
