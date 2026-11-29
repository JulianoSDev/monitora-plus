# Relatório de Avaliação da Experiência de Uso - Parte C (IHC)

- **Disciplina:** Interação Humano-Computador (Profa. Amélia Batista)
- **Sistema:** Monitora+ (Sistema de Agendamento de Monitorias Acadêmicas)
- **Curso / Período / Turma:** Engenharia de Software - 1º Período - Turma 28M1A - UNIFSA
- **Integrantes e Contribuições:**
  - **Juliano Sávio:** Desenvolvimento do frontend (HTML/CSS/JS) e do backend (Python/Flask), integração com o banco PostgreSQL, publicação e testes.
  - **Davi:** Levantamento e escrita dos requisitos funcionais, não funcionais e regras de negócio.
  - **Augusto:** Modelagem das tabelas do banco de dados, regras de validação de vagas/horários e revisão dos fluxos.
  - **Allan:** Avaliação heurística de interface (IHC), roteiro de testes de usabilidade e revisão de privacidade (LGPD).
- **Data de entrega:** 02/12/2026

---

## 1. Fundamentos de IHC e Coerência com os Requisitos (Seção 6.9)

A interface do Monitora+ foi organizada seguindo o processo de Design Centrado no Ser Humano (ISO 9241-210). Para diminuir os Golfos de Execução e de Avaliação (Donald Norman) e evitar excesso de informações na mesma tela (Lei de Hick-Hyman), o agendamento foi dividido em 3 passos simples: `1. Escolher monitoria -> 2. Data e horário -> 3. Confirmar`.

| Requisito Funcional (RF) | Tela / Fluxo no Sistema | Conceito de IHC Aplicado |
| --- | --- | --- |
| **RF01** - Criar conta e autenticar estudante ou monitor | Tela de Login e Cadastro (matrícula/e-mail e login com Google) | **Privacidade por Design (LGPD) e Segurança Utilizável:** protege os agendamentos atrás de login e mostra erros de preenchimento logo abaixo de cada campo (Heurística 9). |
| **RF02** - Consultar horários disponíveis | **Passo 1** (Lista com filtro Presencial/Online ou Grade Semanal) e **Passo 2** (Calendário e horários do dia) | **Lei de Hick-Hyman e Lei de Fitts:** separa a escolha da disciplina da escolha do horário, com botões de toque amplos no celular (mínimo de 44px) e barra de navegação inferior. |
| **RF03** - Solicitar atendimento | **Passo 3 (Confirmar atendimento)**, janela de revisão e comprovante com protocolo `#MON-2026-XXX` | **Redução do Golfo de Avaliação:** mostra um resumo claro antes de gravar e exibe o comprovante imediato com disciplina, monitor, sala e número de protocolo. |
| **RF04** - Acompanhar e reagendar atendimentos | Aba **Meus Agendamentos** (data em destaque, status, download `.ics` e botão *Reagendar*) | **Visibilidade do estado do sistema:** permite trocar para um novo horário mantendo a vaga atual garantida até a confirmação final. |
| **RF05** - Cancelar e concluir atendimento | Janela de confirmação e botão **Desfazer** no aviso após cancelar ou concluir | **6ª Regra de Ouro de Shneiderman:** permite reverter rapidamente um cancelamento ou conclusão feitos por engano. |
| **RF06** - Publicar horários (Monitor) | **Painel do Monitor** protegido pelo código do professor da disciplina | **Segurança Utilizável e Prevenção de Erros:** vincula cada monitor somente à sua matéria, evitando alterações acidentais em outras disciplinas. |

---

## 2. Avaliação Heurística com Escala de Severidade (Modelo 7.1)

**Escala de severidade de Nielsen:** `0` Não é problema | `1` Cosmético | `2` Pequeno | `3` Grande | `4` Catastrófico.

| Heurística de Nielsen | O que foi avaliado na interface | Sev. | Situação encontrada | Ajuste realizado |
| --- | --- | --- | --- | --- |
| **1. Visibilidade do estado do sistema** | Indicador de passos `1 -> 2 -> 3`, contagem de vagas em cada horário, contador em *Meus Agendamentos* e comprovante com protocolo. | `0` | **Ponto positivo:** o usuário sabe em que etapa está e quantas vagas restam. | Mantido o aviso imediato na tela e o botão para copiar o comprovante. |
| **2. Correspondência com o mundo real** | Uso de termos conhecidos pelos alunos (`Disciplina`, `Monitor`, `Matrícula`, `Sala 104`) e calendário mensal tradicional. | `0` | **Ponto positivo:** linguagem próxima da rotina acadêmica. | Datas e horários formatados no padrão brasileiro (`DD/MM/AAAA`). |
| **3. Controle e liberdade do usuário** | Botão `Voltar` entre as etapas, cancelamento simples e opção `Desfazer` após cancelar ou concluir. | `1` | **Ponto positivo (após ajuste):** evita que o aluno perca a vaga por um clique acidental. | Adicionado o botão **Desfazer** no aviso inferior por 5,5 segundos. |
| **4. Consistência e padrões** | Cabeçalho fixo, mesma cor para as ações principais e mesmo formato de janela de confirmação em todo o site. | `0` | **Ponto positivo:** segue convenções já conhecidas (Lei de Jakob). | Padronizada a janela de confirmação para agendar, publicar e excluir. |
| **5. Prevenção de erros** | Bloqueio de horários sem vagas, bloqueio de choque de horário no mesmo dia/hora e confirmação antes de finalizar. | `3` *(corrigido)* | **Problema na versão inicial:** o clique em confirmar gravava direto sem tela de revisão e o Passo 3 pedia campos repetidos. | Reduzido o Passo 3 apenas ao campo da dúvida e criada a janela de revisão antes de salvar. |
| **6. Flexibilidade e eficiência de uso** | Atalho `/` para focar a busca, sessão mantida após atualizar a página e alternância entre Lista e Grade Semanal. | `1` | **Ponto positivo:** facilita o uso tanto para quem entra pela primeira vez quanto para quem já conhece o sistema. | O atalho `/` foi configurado para não interferir quando o usuário já está digitando em um campo. |
| **7. Estética e design minimalista** | Uso de espaços limpos, divisórias simples e exibição apenas das informações necessárias em cada passo. | `2` *(corrigido)* | **Problema na versão inicial:** a primeira tela tentava mostrar grade, filtros e formulário ao mesmo tempo. | Separado em 3 etapas com filtro simples de modalidade (`Todas / Presencial / Online`). |
| **9. Ajudar a reconhecer, diagnosticar e corrigir erros** | Mensagens de erro específicas abaixo de cada campo no Login, Cadastro, Passo 3 e Painel do Monitor. | `2` *(corrigido)* | **Problema na versão inicial:** os erros apareciam apenas em uma mensagem geral no fim do formulário. | Cada campo inválido agora recebe destaque, foco automático e texto explicando como corrigir. |
| **10. Ajuda e documentação** | Janela de **Ajuda rápida (FAQ)** no menu do perfil com 4 perguntas diretas sobre o funcionamento. | `1` *(corrigido)* | **Problema na versão inicial:** não havia explicação rápida sobre reagendamento e acesso do monitor. | Criado o FAQ acessível pelo menu e fechado pela tecla `ESC`. |

---

## 3. Teste de Usabilidade, Métricas e SUS

**Cuidados éticos e protocolo:** participação voluntária, deixando claro que **o objeto do teste é o sistema, e não o participante**. Foi utilizado o protocolo de *"pensar em voz alta"*, sem indicar em qual botão clicar.

### Tarefas Aplicadas
1. **Tarefa 1 (Localizar horário):** *"Você precisa de ajuda em Interação Humano-Computador em um dia que tenha vaga disponível. Encontre uma opção livre no sistema."*
2. **Tarefa 2 (Solicitar atendimento):** *"Agende esse atendimento informando que a sua dúvida é sobre heurísticas de usabilidade."*
3. **Tarefa 3 (Conferir confirmação):** *"Confirme na tela de agendamentos se o seu pedido ficou registrado e localize o número do protocolo."*

### Quadro de Métricas Observadas

| Participante / Contexto | Tarefa 1 (sucesso / tempo / erros) | Tarefa 2 (sucesso / tempo / erros) | Tarefa 3 (sucesso / tempo / erros) | Nota SUS (0-100) | Observações registradas |
| --- | --- | --- | --- | --- | --- |
| **Participante P1** (Computador 1440x900) | Sim / 10s / 0 erros | Sim / 13s / 0 erros | Sim / 4s / 0 erros | **87,5** | Usou a busca para achar IHC, revisou os dados na janela de confirmação e localizou o protocolo `#MON-2026-001` rapidamente. |
| **Participante P2** (Celular 390x844) | Sim / 9s / 0 erros | Sim / 13s / 0 erros | Sim / 4s / 0 erros | **85,0** | Navegou pela barra inferior no celular sem dificuldade, destacou o tamanho bom dos botões de horário e conferiu o protocolo `#MON-2026-002`. |

*(Referência da escala SUS: questionário de 10 perguntas de 1 a 5, gerando nota de 0 a 100. A média de referência da literatura é 68; a média obtida nos testes foi 86,25.)*

---

## 4. Entrevista Semiestruturada com Usuários

1. *"Como você costuma descobrir os horários e marcar uma monitoria hoje?"*
2. *"Conte como foi a última vez que você tentou tirar uma dúvida com um monitor."*
3. *"Que informações você precisa ver antes de decidir um horário de monitoria?"*
4. *"Durante o uso do sistema, em algum momento você ficou na dúvida do que ia acontecer ao clicar em algum botão?"*
5. *"Se você precisasse cancelar uma monitoria em cima da hora, o que esperaria encontrar na tela?"*
6. *"Pensando no uso pelo celular no dia a dia, o que facilitaria ou atrapalharia nessa interface?"*

### Resumo das Respostas
- **Participante P1:** contou que normalmente pergunta no grupo da sala se o monitor vai atender e já aconteceu de chegar ao laboratório e não conseguir atendimento. Disse que ver a sala (`Sala 104`), a modalidade (`Presencial / Online`) e o número de vagas livres logo no início ajudou a decidir rápido, e que a janela de confirmação antes de salvar evitou dúvidas.
- **Participante P2:** comentou que quase sempre resolve tudo pelo celular nos intervalos de aula e que abrir planilhas na tela pequena atrapalha. Achou prática a barra fixa na parte de baixo da tela, os botões grandes para escolher o horário e a opção de *Desfazer* caso aperte em cancelar sem querer.

---

## 5. Ética, Privacidade (LGPD), Segurança Utilizável e Acessibilidade (Modelo 7.4)

| Tema | O que foi feito no Monitora+ | Base utilizada nas aulas de IHC |
| --- | --- | --- |
| **Privacidade e LGPD** | Coleta apenas os dados necessários (nome, matrícula, e-mail e turma/disciplina, sem pedir CPF ou telefone). Permite baixar os próprios dados em JSON e excluir a conta nas configurações. | **LGPD (Lei 13.709/2018)** - princípio da necessidade e direitos do titular. |
| **Sem padrões enganosos (Dark Patterns)** | Os botões de cancelar agendamento, sair e excluir conta ficam visíveis e diretos, sem textos para induzir culpa ou opções pré-marcadas. | Prevenção a *Roach Motel* e *Confirmshaming* (Aula 4). |
| **Segurança utilizável** | O cadastro e a publicação de horários de monitoria exigem o código do professor da disciplina, e cada monitor só vê os alunos da sua matéria. | Segurança como padrão sem dificultar o uso pelo aluno (Aula 4). |
| **Acessibilidade (WCAG 2.2)** | Janela de **Configurações (`Alt + ,`)** com temas Claro, Escuro e Alto Contraste, aumento de fonte (88% a 152%), filtros para daltonismo, espaçamento para dislexia, guia de leitura, foco visível no teclado, botões ampliados, leitura em voz alta e **VLibras** opcional. | **WCAG 2.2 (POUR)**, **eMAG**, **Lei Brasileira de Inclusão (Lei 13.146/2015)** e **VLibras** (Aula 4). |

---

## 6. Melhorias Aplicadas no Sistema a partir da Avaliação

1. **Adaptação para celular (Lei de Fitts):** barra de navegação inferior fixa no celular (`Agendar`, `Agenda`, `Painel` e `Ajustes`), botão de confirmação fixo no rodapé das etapas 2 e 3 e botões de horário em duas colunas com altura mínima de 48px.
2. **Limpeza visual das etapas 1 a 3:** inclusão do filtro rápido (`Todas | Presencial | Online`), remoção de textos repetidos em cada linha, comprovante completo com monitor e local e destaque para agendamentos com status `Confirmado`.
3. **Erros explicados por campo (Heurística 9) e FAQ (Heurística 10):** mensagens de erro posicionadas abaixo do campo correspondente com foco automático, além da janela de Ajuda rápida com 4 tópicos.
4. **Reagendamento direto e botão Desfazer:** opção *Reagendar* que mantém a vaga antiga até a escolha da nova data (preservando o protocolo) e botão *Desfazer* no aviso logo após cancelar ou concluir.
5. **Central de Configurações com recursos de acessibilidade e LGPD:** reunião dos ajustes de contraste, fonte, daltonismo, dislexia, leitura em voz alta, VLibras sob demanda e exportação/exclusão de dados da conta.
6. **Isolamento do painel por disciplina:** garantia no servidor de que cada monitor publique horários e veja apenas os agendamentos da sua própria matéria.
