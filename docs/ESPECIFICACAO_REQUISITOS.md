# Especificação de Requisitos e Documentação Técnica — Sistema Monitora+

**CENTRO UNIVERSITÁRIO SANTO AGOSTINHO (UNIFSA)**  
**Curso:** Bacharelado em Engenharia de Software — 1º Período — Turma 28M1A  
**Disciplina:** Introdução à Engenharia de Software (Prof. Francisco Canindé)  
**Atividade:** 3ª Avaliação da Aprendizagem — Atividade Avaliativa Integradora (Parte A)  
**Sistema:** Monitora+ — Sistema de Agendamento de Monitorias Acadêmicas  
**Data e Versão:** 28/11/2026 — Versão 1.0  

**Equipe de Desenvolvimento e Contribuições:**
- **Juliano Sávio:** Desenvolvimento da interface web (HTML, CSS e JavaScript) e da API (Python e Flask), integração com o banco de dados PostgreSQL, implantação do servidor e execução dos testes.
- **Davi:** Levantamento e redação dos requisitos funcionais, requisitos não funcionais e regras de negócio por módulo operacional.
- **Augusto:** Modelagem relacional do banco de dados, especificação dos casos de uso e validação das regras de controle de vagas e conflitos de agenda.
- **Allan:** Avaliação heurística de usabilidade (IHC), condução e registro dos testes com usuários, adequação de acessibilidade e revisão dos critérios da LGPD.

## 1. Identificação e Descrição do Problema (Seções 6.1 e 6.2)

### 1.1 Contexto Atual e Justificativa
No ambiente acadêmico do ensino superior, o atendimento de monitoria é um dos principais apoios para reduzir a retenção e melhorar o aproveitamento em disciplinas com maior carga prática e teórica, como Algoritmo e Programação, Matemática Discreta, Arquitetura de Computadores e Interação Humano-Computador. Apesar dessa importância, a marcação dos atendimentos ainda ocorre, na maioria das turmas, de forma manual e descentralizada, por meio de mensagens em grupos de WhatsApp, avisos verbais em sala ou planilhas avulsas.

Esse funcionamento informal prejudica diretamente três públicos envolvidos no processo:

1. **Corpo discente (estudantes):** os alunos enfrentam dificuldade para encontrar em um único lugar quais disciplinas possuem monitoria ativa na semana, quais horários ainda dispõem de vagas e em qual laboratório ou sala virtual ocorrerá a sessão. Como não há verificação automática no momento do pedido, ocorrem choques de horário entre atendimentos distintos e deslocamentos desnecessários até salas que já atingiram a lotação máxima.
2. **Monitores acadêmicos:** os estudantes selecionados para a monitoria recebem solicitações dispersas fora do horário de estudo, não dispõem de uma lista prévia com o tema da dúvida de cada colega para preparar exercícios direcionados e precisam controlar alterações, desistências e presenças sem apoio de uma ferramenta própria.
3. **Docentes orientadores e coordenação de curso:** sem um controle de acesso vinculado à disciplina, planilhas abertas podem ser editadas por terceiros sem validação do professor responsável. Além disso, a falta de registro padronizado dificulta o acompanhamento da procura por matéria ao longo do semestre.

### 1.2 Escopo da Solução Proposta
O sistema **Monitora+** foi projetado e construído para substituir esse controle manual por uma aplicação web responsiva, acessível em computadores e celulares, estruturada sobre uma API REST em Python (Flask) e banco de dados relacional PostgreSQL.

O documento a seguir organiza a especificação completa do sistema em conformidade com o roteiro da disciplina (Seções 6.1 a 6.9) e com a estrutura modular da engenharia de requisitos. Para manter total transparência entre o documento e o software entregue, cada requisito indica claramente seu estágio de implementação: **Implementado na v1.0** (presente e funcional no sistema entregue) ou **Previsto para Fase 2** (evolução planejada para expansão institucional).

## 2. Objetivos do Sistema (Seção 6.3)

### 2.1 Objetivo Geral
Centralizar e organizar a divulgação de horários, a reserva de vagas e o acompanhamento de monitorias acadêmicas em uma plataforma web única, garantindo controle de lotação por sala, prevenção de conflitos de agenda, autorização docente por disciplina e recursos de acessibilidade.

### 2.2 Objetivos Específicos
1. **Unificar a consulta de disponibilidade:** permitir que o estudante visualize as disciplinas ofertadas no período, os monitores responsáveis, o local ou link da sala, a modalidade de atendimento (presencial ou remota) e o saldo atualizado de vagas em formato de lista ou grade semanal.
2. **Assegurar a integridade das reservas no banco de dados:** impedir, por meio de travas transacionais no servidor, que um horário receba mais alunos do que sua capacidade máxima, que o mesmo estudante reserve duas sessões no mesmo dia e faixa horária ou que ultrapasse o limite semanal de agendamentos ativos.
3. **Garantir controle docente sobre a oferta de horários:** vincular cada conta de monitor exclusivamente à sua disciplina mediante código privado fornecido pelo professor responsável, bloqueando publicações ou exclusões não autorizadas.
4. **Formalizar o registro e o ciclo de vida do atendimento:** emitir comprovante imediato com número de protocolo único para cada agendamento, disponibilizar arquivo de calendário padrão (formato iCalendar), permitir o reagendamento direto preservando o protocolo e oferecer opção de desfazer em cancelamentos ou conclusões.
5. **Promover inclusão digital e proteção de dados pessoais:** oferecer painel de configurações com modos de alto contraste, ajuste tipográfico, filtros para daltonismo, suporte a leitura facilitada e VLibras, além de ferramentas de portabilidade e exclusão de conta alinhadas à Lei Geral de Proteção de Dados (Lei nº 13.709/2018).

## 3. Público-Alvo, Interessados e Perfis de Acesso (Seção 6.4)

O controle de acesso do sistema adota o modelo baseado em papéis (RBAC), diferenciando as permissões de acordo com o vínculo do usuário autenticado e relacionando as demais partes interessadas do ambiente universitário.

| Ator / Interessado | Classificação | Descrição e Nível de Permissão no Sistema |
| --- | --- | --- |
| **Visitante** | Usuário externo (não autenticado) | Pessoa que acessa o endereço público do portal antes de iniciar sessão. Pode visualizar a apresentação institucional, consultar as disciplinas cadastradas na base e acessar as telas de login e criação de conta. |
| **Estudante (Discente)** | Usuário autenticado (perfil estudante) | Aluno regularmente matriculado no curso, identificado por matrícula e e-mail institucional ou conta Google. Possui permissão para consultar horários futuros, reservar vagas (até quatro agendamentos ativos simultâneos), registrar o tópico da dúvida, exportar evento para calendário, reagendar, cancelar reservas próprias, personalizar preferências de acessibilidade, exportar seus dados cadastrais e excluir a própria conta. |
| **Monitor Acadêmico** | Usuário autenticado (perfil monitor) | Discente selecionado para a monitoria de uma disciplina específica, validado no cadastro pelo código do professor. Mantém todas as permissões de estudante para agendar monitorias em outras matérias que esteja cursando e recebe acesso exclusivo ao Painel do Monitor da sua disciplina para cadastrar novos horários, remover horários sem reservas confirmadas, consultar a lista de alunos inscritos com suas respectivas dúvidas e marcar atendimentos como concluídos. |
| **Professor Orientador** | Parte interessada interna (docente) | Docente responsável pela disciplina ofertada. Atua na autorização dos monitores por meio do código privado da matéria (armazenado no banco sob hash criptográfico), garantindo que somente discentes aprovados gerenciem a agenda daquela disciplina. |
| **Coordenação de Curso** | Parte interessada interna (gestão) | Setor acadêmico responsável pela definição das disciplinas participantes do programa de monitoria a cada período letivo e pelo acompanhamento pedagógico da oferta de vagas. |

## 4. Especificação de Requisitos Funcionais e Regras de Negócio por Módulo (Seções 6.5 e 6.7)

Os requisitos funcionais abaixo detalham o comportamento do sistema dividido em sete módulos operacionais. Os Módulos 01 a 06 documentam as funcionalidades integralmente implementadas e testadas na Versão 1.0 do Monitora+. O Módulo 07 reúne os requisitos de expansão institucional levantados pela equipe para a Fase 2 do projeto.

### 4.1 Módulo 01: Autenticação, Gestão de Conta e Segurança

Módulo responsável pela identificação dos estudantes e monitores, validação do vínculo com a disciplina, proteção da sessão e cumprimento dos direitos do titular previstos na legislação de proteção de dados.

| ID | Nome do Requisito | Descrição Funcional | Prioridade | Critério de Aceitação (Como Verificar) | Estágio |
| --- | --- | --- | --- | --- | --- |
| **RF01** | Cadastro de Estudantes e Monitores | O sistema deve permitir o cadastro de novos usuários nos perfis de Estudante (informando nome completo, matrícula de 5 a 12 dígitos, e-mail, turma e senha) ou Monitor (informando disciplina vinculada e código privado do professor). | Alta | Ao submeter o formulário com dados válidos, a conta é gravada no PostgreSQL, a sessão é iniciada e o usuário é direcionado à tela inicial. Se houver campo inválido, a mensagem de erro aparece abaixo do respectivo campo. | Implementado (v1.0) |
| **RF02** | Login por Matrícula ou E-mail e Senha | O sistema deve autenticar usuários cadastrados mediante matrícula ou endereço de e-mail combinados com a senha, emitindo sessão segura em cookie restrito ao protocolo HTTP e token contra falsificação de requisição. | Alta | Informar matrícula ou e-mail válido e senha correta na tela de entrada; verificar o redirecionamento para a área logada e o bloqueio com erro 401 quando a senha estiver incorreta. | Implementado (v1.0) |
| **RF03** | Autenticação Social com Google (OAuth 2.0) | O sistema deve permitir o login por meio de conta Google utilizando o serviço Google Identity Services, validando a assinatura do token no servidor e conduzindo novos usuários a uma etapa complementar para informar matrícula e perfil. | Alta | Clicar em Continuar com Google, selecionar uma conta válida e confirmar a entrada direta (para contas já vinculadas) ou a abertura do formulário complementar de matrícula no primeiro acesso. | Implementado (v1.0) |
| **RF04** | Conector Institucional Gennera | O sistema deve disponibilizar na tela de entrada a opção dedicada ao portal acadêmico Gennera, exibindo orientação institucional enquanto aguarda a liberação das credenciais de integração pela equipe de TI da instituição. | Média | Acionar o botão Gennera na tela de login e verificar a abertura da janela informativa e a resposta controlada da rota de integração no servidor. | Implementado (v1.0) |
| **RF05** | Encerramento de Sessão com Revogação no Servidor | O sistema deve permitir o encerramento da sessão a partir do menu do usuário ou da janela de configurações, removendo os cookies do navegador e incrementando a versão do token do usuário no banco de dados para invalidar acessos anteriores. | Alta | Clicar em Sair, atualizar a página (F5) e confirmar o retorno imediato à tela de login, sem possibilidade de reutilizar o token encerrado em chamadas diretas à API. | Implementado (v1.0) |
| **RF06** | Portabilidade e Exclusão de Conta (LGPD) | O sistema deve permitir ao usuário autenticado exportar todos os seus dados pessoais, preferências e histórico de agendamentos em arquivo estruturado (JSON) e solicitar a exclusão definitiva de sua conta e reservas associadas. | Alta | Acessar Configurações, abrir a seção Conta e LGPD, acionar a exportação para validar o arquivo baixado e testar a exclusão mediante confirmação, verificando a remoção do registro no banco. | Implementado (v1.0) |

**Regras de Negócio Associadas ao Módulo 01:**
- **RN01 (Unicidade de Matrícula e E-mail):** não é permitido o registro de mais de uma conta com o mesmo número de matrícula (5 a 12 dígitos numéricos) ou com o mesmo endereço de e-mail.
- **RN02 (Política de Senha e Criptografia):** as senhas devem possuir no mínimo 8 caracteres (respeitando o teto de 72 bytes do algoritmo bcrypt) e são armazenadas exclusivamente em formato de hash criptográfico irreversível.
- **RN03 (Validação do Código Docente):** a criação de conta com perfil de Monitor só é efetivada se o código informado corresponder ao hash bcrypt cadastrado para a disciplina selecionada.
- **RN04 (Proteção contra Vínculo Indevido no Login Google):** caso um endereço de e-mail já esteja cadastrado em uma conta criada apenas com senha local, o login via Google não sobrescreve nem assume essa conta automaticamente, retornando aviso de conflito (código 409) para proteger o titular original.

### 4.2 Módulo 02: Catálogo de Disciplinas, Busca e Grade de Disponibilidade

Módulo responsável pela apresentação das disciplinas do curso, localização rápida por texto ou modalidade e visualização dos horários disponíveis em lista, grade semanal e calendário mensal.

| ID | Nome do Requisito | Descrição Funcional | Prioridade | Critério de Aceitação (Como Verificar) | Estágio |
| --- | --- | --- | --- | --- | --- |
| **RF07** | Listagem de Disciplinas e Saldo de Vagas | O sistema deve apresentar as seis disciplinas do período letivo contendo nome completo, sigla, tema da monitoria, nome dos monitores vinculados, sala física ou ambiente virtual, modalidade e total atualizado de vagas futuras disponíveis. | Alta | Acessar a tela Inicial ou a Etapa 1 de agendamento e conferir a exibição das seis disciplinas com a soma de vagas calculada diretamente a partir dos horários futuros ativos no banco. | Implementado (v1.0) |
| **RF08** | Busca Textual Rápida por Teclado | O sistema deve disponibilizar barra de busca instantânea acionável por clique ou pela tecla de atalho `/`, filtrando disciplinas e horários pelo nome da matéria, sigla, tópico ou nome do monitor, independentemente de acentuação ou letras maiúsculas. | Alta | Pressionar `/` na Etapa 1, digitar parte do nome de uma disciplina ou monitor e verificar a atualização imediata da listagem sem recarregamento da página. | Implementado (v1.0) |
| **RF09** | Filtragem por Modalidade e Disciplina | O sistema deve permitir restringir a visualização das monitorias por modalidade de atendimento (Todas, Presencial ou Online) e por abas rápidas de disciplina. | Alta | Selecionar o filtro Presencial ou Online na Etapa 1 e confirmar que apenas as disciplinas compatíveis com a modalidade escolhida permanecem listadas. | Implementado (v1.0) |
| **RF10** | Visualização em Grade Semanal Interativa | O sistema deve permitir alternar a Etapa 1 entre o modo de Lista e o modo de Grade Semanal, organizando os blocos de atendimento nas quatro faixas horárias do turno ao longo dos dias úteis da semana (Segunda a Sexta). | Alta | Clicar no botão Grade Semanal na Etapa 1 e verificar a distribuição das sessões por dia da semana e faixa de horário, com indicação de vagas e data em cada bloco. | Implementado (v1.0) |
| **RF11** | Calendário Mensal de Datas Disponíveis | Ao selecionar uma disciplina, o sistema deve exibir na Etapa 2 um calendário mensal interativo que destaca apenas os dias futuros que possuem horários com vagas abertas, bloqueando datas passadas ou esgotadas. | Alta | Escolher uma disciplina na Etapa 1 e verificar na Etapa 2 que apenas os dias com horários livres podem ser selecionados, exibindo ao lado as faixas horárias daquele dia. | Implementado (v1.0) |

**Regras de Negócio Associadas ao Módulo 02:**
- **RN05 (Ocultação Automática de Horários Passados):** a consulta de disponibilidade filtra no banco de dados apenas horários cuja data e hora de início ainda não tenham ocorrido no fuso horário local (`America/Sao_Paulo`), impedindo que sessões encerradas apareçam para reserva.
- **RN06 (Exibição de Lotação em Tempo Real):** a quantidade de vagas restantes exibida em cada horário corresponde à capacidade total cadastrada menos o número de agendamentos com status Confirmado naquele bloco.

### 4.3 Módulo 03: Painel do Monitor e Gestão de Oferta de Horários

Módulo voltado aos discentes monitores para configuração da agenda de atendimento de sua disciplina e acompanhamento dos alunos inscritos.

| ID | Nome do Requisito | Descrição Funcional | Prioridade | Critério de Aceitação (Como Verificar) | Estágio |
| --- | --- | --- | --- | --- | --- |
| **RF12** | Publicação de Novos Horários de Atendimento | O sistema deve permitir ao monitor publicar novos horários de atendimento para sua disciplina, informando data futura, faixa horária padronizada, limite de vagas (entre 1 e 15) e o código de autorização do professor. | Alta | Acessar o Painel do Monitor, preencher data, faixa horária, capacidade e código docente válido, confirmar na janela de revisão e verificar o novo horário disponível na agenda da disciplina. | Implementado (v1.0) |
| **RF13** | Exclusão Segura de Horários Publicados | O sistema deve permitir ao monitor remover um horário publicado de sua disciplina caso ainda não existam estudantes com agendamento confirmado naquele bloco, utilizando exclusão lógica para preservar o histórico do banco. | Alta | No Painel do Monitor, acionar a exclusão de um horário sem reservas ativas e verificar sua remoção da grade; tentar excluir um horário com aluno confirmado e validar o bloqueio com código 409. | Implementado (v1.0) |
| **RF14** | Isolamento do Painel por Disciplina | O sistema deve restringir o Painel do Monitor exclusivamente à disciplina vinculada ao perfil do monitor autenticado, exibindo os alunos agendados (com nome, matrícula, horário e descrição da dúvida) e permitindo filtrar entre atendimentos ativos e histórico completo. | Alta | Entrar com conta de monitor de uma disciplina específica, abrir o Painel do Monitor e confirmar que apenas horários e reservas daquela matéria são retornados pela API. | Implementado (v1.0) |

**Regras de Negócio Associadas ao Módulo 03:**
- **RN07 (Duração e Faixas Horárias Padronizadas):** todas as sessões possuem duração fixa de 40 minutos e devem ser alocadas em uma das quatro faixas institucionais: `14:00 - 14:40`, `15:00 - 15:40`, `16:30 - 17:10` ou `18:30 - 19:10`.
- **RN08 (Limites de Capacidade e Antecedência da Oferta):** cada horário publicado deve ofertar no mínimo 1 e no máximo 15 vagas, com data situada entre o dia atual (em horário futuro) e o limite máximo de 365 dias à frente, sendo proibida a duplicação de horário ativo na mesma disciplina, data e hora inicial.

### 4.4 Módulo 04: Solicitação de Agendamento, Validação de Conflitos e Comprovante

Módulo responsável pela jornada de reserva em três etapas, validação transacional de regras de negócio no servidor e emissão de comprovante e convite de calendário.

| ID | Nome do Requisito | Descrição Funcional | Prioridade | Critério de Aceitação (Como Verificar) | Estágio |
| --- | --- | --- | --- | --- | --- |
| **RF15** | Solicitação de Atendimento com Registro de Dúvida | Na Etapa 3 do agendamento, o sistema deve apresentar o resumo completo da sessão escolhida (disciplina, monitor, data, horário, local e vagas) e solicitar ao estudante a descrição do tópico da dúvida (entre 4 e 180 caracteres), exibindo janela de confirmação prévia antes de gravar. | Alta | Selecionar um horário na Etapa 2, avançar à Etapa 3, preencher a dúvida, clicar em Confirmar agendamento, revisar os dados na janela de confirmação e concluir a reserva. | Implementado (v1.0) |
| **RF16** | Emissão de Comprovante com Protocolo Único | Ao efetivar a reserva no banco de dados, o sistema deve gerar um número de protocolo sequencial único no formato `#MON-AAAA-NNN`, exibindo tela de confirmação com botão para copiar o comprovante e atalho para a lista de agendamentos. | Alta | Concluir um agendamento na Etapa 3 e verificar a exibição imediata do cartão de confirmação contendo o código `#MON-2026-XXX` gerado pelo servidor. | Implementado (v1.0) |
| **RF17** | Exportação de Compromisso para Calendário (`.ics`) | O sistema deve gerar e disponibilizar para download um arquivo padrão iCalendar (`.ics`, RFC 5545) contendo título da monitoria, nome do monitor, local, data, hora inicial e final, descrição da dúvida, número do protocolo e lembrete configurável. | Média | Clicar em Baixar lembrete (.ics) na tela de confirmação ou em Meus Agendamentos e verificar o download do arquivo formatado com os dados corretos da sessão. | Implementado (v1.0) |

**Regras de Negócio Associadas ao Módulo 04:**
- **RN09 (Bloqueio Transacional contra Superlotação):** no momento da confirmação, o servidor bloqueia a linha do horário no PostgreSQL (`SELECT ... FOR UPDATE`) e revalida a ocupação; se a última vaga tiver acabado de ser preenchida por outro usuário, a requisição é recusada com código 409.
- **RN10 (Prevenção Obrigatória de Choque de Horário):** o sistema serializa as operações de reserva por usuário (`pg_advisory_xact_lock`) e impede que o estudante confirme uma monitoria caso já possua outro atendimento confirmado na mesma data e hora inicial, mesmo em outra disciplina.
- **RN11 (Limite Semanal de Agendamentos Ativos):** cada estudante pode manter no máximo 4 agendamentos futuros com status Confirmado simultaneamente. Ao atingir esse teto, novas reservas só são liberadas após a conclusão ou o cancelamento de um agendamento ativo.
- **RN12 (Impedimento de Autoagendamento pelo Monitor):** um usuário com perfil de monitor pode agendar monitorias como estudante nas demais disciplinas do curso, mas o servidor bloqueia tentativas de reservar vaga em horários pertencentes à sua própria disciplina (código 403).

### 4.5 Módulo 05: Gestão do Ciclo de Vida, Reagendamento e Cancelamento

Módulo responsável pelo acompanhamento das reservas realizadas, alterações de data/horário, cancelamentos e registro de conclusão dos atendimentos.

| ID | Nome do Requisito | Descrição Funcional | Prioridade | Critério de Aceitação (Como Verificar) | Estágio |
| --- | --- | --- | --- | --- | --- |
| **RF18** | Painel Meus Agendamentos com Filtro por Status | O sistema deve listar na aba Meus Agendamentos todas as reservas do usuário logado, ordenadas por prioridade de status (Confirmado, Concluído e Cancelado), permitindo filtrar a visualização por abas de status. | Alta | Acessar Meus Agendamentos, verificar o cartão da reserva com data, horário, sala, tópico e status, e alternar entre as abas Todos, Confirmados, Concluídos e Cancelados. | Implementado (v1.0) |
| **RF19** | Reagendamento Direto com Preservação de Protocolo | O sistema deve permitir ao estudante reagendar um atendimento confirmado e futuro para outro dia e horário disponível da mesma disciplina, mantendo a vaga original garantida até a confirmação do novo horário e preservando o mesmo número de protocolo. | Alta | Em Meus Agendamentos, clicar em Reagendar em uma reserva confirmada, escolher novo horário livre, confirmar a troca e verificar que a data foi atualizada mantendo o protocolo original. | Implementado (v1.0) |
| **RF20** | Cancelamento e Conclusão com Reversão Rápida (Desfazer) | O sistema deve permitir que o estudante cancele uma reserva confirmada futura (liberando a vaga imediatamente) e que o monitor marque um atendimento de sua disciplina como Concluído, oferecendo em ambos os casos botão Desfazer no aviso de tela por 5,5 segundos. | Alta | Cancelar uma reserva em Meus Agendamentos (ou marcar como Concluído no Painel do Monitor), acionar o botão Desfazer na notificação exibida e verificar a restauração do status Confirmado. | Implementado (v1.0) |

**Regras de Negócio Associadas ao Módulo 05:**
- **RN13 (Controle de Transição de Status):** o ciclo de vida do agendamento admite três estados (`Confirmado`, `Concluído` e `Cancelado`). Somente o estudante titular da reserva pode executar as transições `Confirmado -> Cancelado` e `Cancelado -> Confirmado` (desfazer), enquanto somente o monitor vinculado à disciplina daquele horário pode executar as transições `Confirmado -> Concluído` e `Concluído -> Confirmado` (desfazer).
- **RN14 (Proteção de Registro Histórico em Horários Passados):** após o horário de início da sessão ter sido ultrapassado, o estudante não pode mais cancelar nem reagendar aquele registro, preservando a integridade do histórico de atendimentos.

### 4.6 Módulo 06: Acessibilidade, Personalização Visual e Ajuda Contextual

Módulo dedicado à adequação ergonômica da interface para diferentes perfis de visão, leitura, mobilidade e dispositivos, com persistência das preferências na conta do usuário.

| ID | Nome do Requisito | Descrição Funcional | Prioridade | Critério de Aceitação (Como Verificar) | Estágio |
| --- | --- | --- | --- | --- | --- |
| **RF21** | Central de Configurações de Aparência e Temas | O sistema deve disponibilizar janela de configurações (acessível pelo topo, barra móvel ou atalho `Alt + ,`) permitindo alternar entre modo do Sistema, Claro, Escuro e Alto Contraste (AAA), além de escolher paleta de cor de destaque, família tipográfica e escala de fonte entre 88% e 152%. | Alta | Pressionar `Alt + ,`, abrir a seção Aparência, alternar para o modo Escuro ou Alto Contraste AAA e ajustar o controle de tamanho da fonte, verificando a aplicação imediata em toda a interface. | Implementado (v1.0) |
| **RF22** | Recursos Assistivos de Leitura, Daltonismo, Teclado e Libras | O sistema deve oferecer na seção Acessibilidade filtros cromáticos para daltonismo (Protanopia, Deuteranopia, Tritanopia e Monocromático), espaçamento ampliado para dislexia, régua de guia de leitura, contorno reforçado de foco por teclado, botões e alvos ampliados, redução de animações, leitura em voz alta (síntese de fala em português) e ativação opcional do widget VLibras. | Alta | Ativar os controles na seção Acessibilidade das configurações e confirmar a aplicação visual da guia de leitura, do filtro de daltonismo, da leitura por voz (`Alt + L`) e do carregamento do VLibras. | Implementado (v1.0) |
| **RF23** | Sincronização de Preferências no Banco de Dados | O sistema deve salvar as preferências visuais e de acessibilidade do usuário autenticado em coluna JSONB no PostgreSQL (`/api/prefs`), restaurando-as automaticamente ao recarregar a página ou acessar a conta em outro navegador. | Média | Alterar o tema para Escuro estando logado, observar a indicação Salvo na conta, recarregar a página (`F5`) e confirmar que o tema permanece aplicado. | Implementado (v1.0) |
| **RF24** | Ajuda Rápida Contextual (FAQ) | O sistema deve disponibilizar no menu do perfil uma janela de perguntas frequentes em formato de acordeão acessível por teclado, explicando o passo a passo de agendamento, reagendamento, duração das sessões e regras do perfil de monitor. | Média | Abrir o menu do usuário no canto superior direito, clicar em Ajuda rápida (FAQ), expandir os tópicos e fechar a janela utilizando a tecla `ESC`. | Implementado (v1.0) |

### 4.7 Módulo 07: Backlog de Evolução Institucional (Fase 2 — Fora do Escopo da v1.0)

Durante a etapa de concepção e análise de requisitos pela equipe, foram mapeadas funcionalidades complementares voltadas a uma futura implantação institucional integrada ao sistema acadêmico da faculdade. Em conformidade com as orientações da atividade integradora — que priorizam a entrega de um sistema funcional, enxuto e 100% coerente entre documentação e protótipo —, os requisitos abaixo foram documentados como **Backlog da Fase 2 (não exigidos na Versão 1.0)**:

| ID | Nome do Requisito Planejado (Fase 2) | Descrição Funcional Prevista para Expansão Futura | Prioridade Futura | Situação Atual na Versão 1.0 |
| --- | --- | --- | --- | --- |
| **RF25 (Fase 2)** | Lista de Espera Automatizada | Permitir que o estudante entre em uma fila de espera quando todas as vagas de um horário estiverem ocupadas, promovendo o próximo inscrito caso ocorra uma desistência. | Desejável | Na v1.0, horários sem saldo exibem indicação de lotado e ficam bloqueados para seleção até que uma vaga seja liberada por cancelamento. |
| **RF26 (Fase 2)** | Check-in Presencial por QR Code / PIN e Controle de Faltas | Validar a presença do estudante em sala mediante leitura de QR Code ou código PIN gerado na sessão e suspender temporariamente novos agendamentos após acúmulo de faltas não justificadas. | Desejável | Na v1.0, o controle de comparecimento é realizado diretamente pelo monitor da disciplina por meio do botão Concluir em seu painel. |
| **RF27 (Fase 2)** | Avaliação Pós-Atendimento (1 a 5 Estrelas) | Permitir que alunos com presença concluída avaliem a clareza e a didática do atendimento com nota de 1 a 5 estrelas e comentário opcional. | Desejável | Previsto para a Fase 2, após consolidação do histórico de atendimentos concluídos. |
| **RF28 (Fase 2)** | Emissão de Certificados e Horas Complementares (ACC) | Contabilizar automaticamente a carga horária acumulada pelo estudante e pelo monitor ao longo do semestre e emitir declaração em PDF com código de verificação digital. | Desejável | Na v1.0, o sistema emite o comprovante individual com protocolo `#MON-AAAA-NNN` e permite exportar todo o histórico da conta em JSON. |
| **RF29 (Fase 2)** | Notificações Externas por E-mail/WhatsApp e API de Videoconferência | Disparar lembretes automáticos por e-mail ou mensageria duas horas antes da sessão e gerar salas virtuais dinâmicas via API do Google Meet ou Zoom. | Desejável | Na v1.0, a confirmação é imediata em tela e o aluno baixa o arquivo `.ics` com alarme configurável (15, 30 ou 60 minutos antes) para seu aplicativo de agenda. |
| **RF30 (Fase 2)** | Painel Gerencial da Coordenação e Relatórios Consolidados | Disponibilizar visão administrativa para coordenadores com indicadores de comparecimento por curso, homologação mensal de bolsas e publicação de editais. | Desejável | Na v1.0, a coordenação atua na distribuição dos códigos docentes por matéria e a consulta gerencial encontra-se mapeada na Seção 6.8. |

## 5. Detalhamento de Casos de Uso Principais

### 5.1 Caso de Uso UC01: Agendar Sessão de Monitoria em 3 Etapas
- **Ator Principal:** Estudante autenticado (ou Monitor agendando atendimento em outra disciplina).
- **Pré-condição:** Usuário com sessão ativa no sistema e existência de ao menos um horário futuro com vaga disponível na disciplina desejada.
- **Pós-condição:** Reserva gravada no banco de dados com status Confirmado, saldo de vagas do horário atualizado, protocolo único emitido e arquivo de calendário disponível para download.
- **Fluxo Principal:**
  1. O estudante acessa a aba Agendar (ou clica em Agendar monitoria na tela Inicial).
  2. O sistema apresenta o Passo 1 com as seis disciplinas ofertadas, exibindo modalidade, sala, monitor responsável e quantidade de vagas futuras disponíveis.
  3. O estudante utiliza opcionalmente a busca textual (`/`) ou o filtro de modalidade (Presencial / Online) e seleciona a disciplina desejada.
  4. O sistema avança ao Passo 2, consulta no servidor os horários futuros da disciplina selecionada e destaca no calendário mensal os dias que possuem vagas livres.
  5. O estudante escolhe uma data disponível no calendário, seleciona uma das faixas de 40 minutos listadas à direita e clica em Continuar.
  6. O sistema exibe o Passo 3 contendo o resumo completo da sessão escolhida e o campo para descrição da dúvida.
  7. O estudante descreve o tópico ou conteúdo que deseja revisar (entre 4 e 180 caracteres) e aciona o botão Confirmar agendamento.
  8. O sistema abre a janela de confirmação prévia com todos os dados para revisão final.
  9. O estudante confirma a operação clicando em Sim, confirmar vaga.
  10. O servidor adquire a trava transacional do usuário e do horário no PostgreSQL, valida que o horário é futuro, que há vaga disponível, que o aluno não possui choque de horário na mesma data/faixa e que não ultrapassou o limite de 4 agendamentos ativos, grava a reserva com protocolo sequencial e retorna código HTTP 201.
  11. O sistema apresenta a tela de Monitoria confirmada com o número do protocolo (`#MON-2026-XXX`) e os botões para copiar o comprovante ou baixar o lembrete `.ics`.
- **Fluxos Alternativos e de Exceção:**
  - **FA01 (Escolha pela Grade Semanal):** no passo 3, o estudante pode alternar para a visualização em Grade Semanal e clicar diretamente sobre o bloco de horário desejado na tabela de segunda a sexta, avançando para a seleção daquele horário no Passo 2.
  - **FE01 (Última Vaga Preenchida Simultaneamente):** no passo 10, caso outro estudante confirme a última vaga do horário instantes antes, o banco rejeita a gravação com código HTTP 409; o sistema exibe aviso explicativo e atualiza a listagem de vagas.
  - **FE02 (Choque de Horário ou Limite de 4 Agendamentos Ativos):** no passo 10, se o servidor identificar que o aluno já possui reserva confirmada no mesmo dia e faixa horária ou já atingiu 4 agendamentos futuros ativos, a operação é bloqueada com código HTTP 409 e mensagem orientando o usuário.

### 5.2 Caso de Uso UC02: Reagendar ou Cancelar Atendimento
- **Ator Principal:** Estudante titular do agendamento.
- **Pré-condição:** Possuir agendamento com status Confirmado em data e horário futuros.
- **Pós-condição:** Horário da reserva atualizado (mantendo o protocolo original) no caso de reagendamento, ou status alterado para Cancelado com vaga devolvida à grade pública no caso de cancelamento.
- **Fluxo Principal (Reagendamento):**
  1. O estudante acessa a aba Meus Agendamentos e localiza a reserva confirmada.
  2. O estudante clica no botão Reagendar do cartão selecionado.
  3. O sistema abre a seleção de novos horários disponíveis daquela mesma disciplina, exibindo um aviso de que a vaga atual permanece garantida até a confirmação da troca.
  4. O estudante escolhe a nova data e faixa horária e confirma a alteração.
  5. O servidor trava o usuário e os dois horários envolvidos (em ordem crescente de identificador para impedir impasse entre transações), valida a disponibilidade e ausência de choque no horário de destino, atualiza o vínculo da reserva mantendo o mesmo número de protocolo e libera a vaga anterior.
- **Fluxo Alternativo (Cancelamento com Opção de Desfazer):**
  1. Em Meus Agendamentos, o estudante clica em Cancelar sobre uma reserva confirmada e confirma a decisão na janela de diálogo.
  2. O servidor atualiza o status da reserva para Cancelado (`PATCH /api/schedules/:id/status`), devolvendo imediatamente a vaga ao horário.
  3. A interface exibe notificação no canto inferior contendo o botão Desfazer durante 5,5 segundos; caso acionado, o sistema reenvia a solicitação de confirmação e restaura a reserva (desde que a vaga continue disponível).

### 5.3 Caso de Uso UC03: Publicar Horário e Concluir Atendimento pelo Monitor
- **Ator Principal:** Monitor Acadêmico autenticado.
- **Pré-condição:** Usuário logado com perfil de monitor vinculado a uma disciplina e em posse do código privado fornecido pelo professor responsável.
- **Pós-condição:** Novo bloco de horário disponível para agendamento na disciplina do monitor, ou atendimento de aluno registrado como Concluído.
- **Fluxo Principal (Publicação de Horário):**
  1. O monitor acessa a aba Painel do Monitor na barra de navegação.
  2. No formulário Publicar novo horário, o sistema já exibe a disciplina do monitor selecionada e bloqueada contra edição.
  3. O monitor seleciona a data futura no calendário, escolhe uma das quatro faixas de 40 minutos, define o limite de vagas (1 a 15) e digita o código do professor.
  4. O monitor clica em Publicar horário na agenda e confirma na janela de revisão.
  5. O servidor verifica a validade da data e faixa, confere o código informado contra o hash bcrypt da disciplina e grava o novo horário no banco (código HTTP 201), atualizando imediatamente a lista de Horários publicados.
- **Fluxo Alternativo (Conclusão de Atendimento):**
  1. Na aba Alunos agendados do Painel do Monitor, o monitor visualiza os estudantes confirmados em sua disciplina e o tema da dúvida de cada um.
  2. Após realizar o atendimento, o monitor clica no botão Concluir correspondente à reserva do aluno e confirma na caixa de diálogo.
  3. O servidor altera o status para Concluído e a interface oferece o botão Desfazer na notificação caso o monitor tenha clicado por engano.

## 6. Requisitos Não Funcionais (Seção 6.6)

| ID | Categoria | Descrição do Requisito Não Funcional | Critério de Verificação e Evidência Técnica |
| --- | --- | --- | --- |
| **RNF01** | **Segurança de Sessão e Senhas** | As senhas de usuários e os códigos docentes das disciplinas devem ser armazenados exclusivamente sob hash criptográfico bcrypt. O token de sessão (JWT) deve trafegar em cookie restrito ao protocolo HTTP (`HttpOnly`), acompanhado de validação de token CSRF em memória para todas as operações de escrita. | Inspecionar a tabela `users` e `offerings` no PostgreSQL, o cliente HTTP em `api.js` e a suíte automatizada `backend/tests/test_security_and_regressions.py` (testes de revogação de sessão no logout e proteção CSRF). |
| **RNF02** | **Proteção da API contra Ataques Web** | O backend deve utilizar exclusivamente consultas SQL parametrizadas (prevenindo injeção de SQL), exigir cabeçalho `Content-Type: application/json` e origem autorizada nas rotas de autenticação, aplicar limitador de taxa contra força bruta e emitir cabeçalhos de segurança (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY` e `Cache-Control: no-store`). | Verificar `backend/app_factory.py` e `backend/api/common.py`, além dos testes automatizados que validam retorno HTTP 415 para payloads fora do padrão JSON e HTTP 429 para excesso de tentativas de login. |
| **RNF03** | **Confiabilidade e Isolamento Transacional** | Operações concorrentes sobre a última vaga de um horário ou agendamentos simultâneos do mesmo estudante devem ser tratadas de forma atômica pelo PostgreSQL, garantindo ausência de superlotação e ausência de agendamentos duplicados no mesmo horário. | Executar os testes de corrida concorrente em `backend/tests/test_backend.py` e `test_security_and_regressions.py`, confirmando que requisições paralelas respeitam a capacidade máxima do horário. |
| **RNF04** | **Desempenho e Eficiência de Recursos** | As consultas de catálogo, horários disponíveis e painel de agendamentos devem responder em tempo inferior a 1,5 segundo em uso normal, operando com baixo consumo de memória (compatível com servidor Linux ARM de 1 GB de RAM) e consultas SQL otimizadas com índices parciais. | Conferir a migration `e9f2a1b4c8d3` (quatro índices compostos no PostgreSQL), as consultas com expressões de tabela comuns (CTEs) nos serviços da API e o teste de carga de 20 requisições simultâneas com 0% de erro. |
| **RNF05** | **Acessibilidade Digital (WCAG 2.2)** | A interface deve ser integralmente operável por teclado (com atalhos dedicados, ordem lógica de tabulação e retenção de foco em janelas modais), possuir marcação semântica e regiões de anúncio para leitores de tela (`aria-live`, `aria-invalid`, `aria-describedby`), oferecer modo de Alto Contraste AAA e integração sob demanda com o VLibras. | Percorrer o fluxo completo por teclado (`Tab`, `/`, `Alt + ,`, `ESC`), inspecionar os atributos de acessibilidade em `index.html` e executar a suíte End-to-End `tests/e2e.rc1.cjs`. |
| **RNF06** | **Usabilidade e Responsividade Mobile-First** | O sistema deve adaptar sua apresentação para computadores (1440x900) e smartphones (a partir de 390x844) sem gerar rolagem horizontal indevida, apresentando barra de navegação inferior fixa e botões com área de toque mínima de 44x44 pixels em telas móveis. | Validar o layout em viewport móvel (`390x844`) na suíte Playwright `tests/e2e.rc1.cjs`, que comprova 0 pixel de transbordo horizontal. |
| **RNF07** | **Privacidade e Minimização de Dados (LGPD)** | O sistema deve coletar apenas dados acadêmicos estritamente necessários à identificação do atendimento (nome, matrícula, e-mail e turma/disciplina), abstendo-se de solicitar CPF, telefone ou endereço residencial, e garantindo que nenhum segredo ou credencial seja gravado no histórico do repositório Git. | Revisar os formulários de cadastro, o arquivo de modelo `backend/.env.example` e a varredura de histórico com a ferramenta Gitleaks (47 commits verificados com zero vazamento). |
| **RNF08** | **Padronização de Contrato JSON e Contingência Offline** | Todos os endpoints sob `/api/*` devem retornar respostas estruturadas em JSON (inclusive em falhas HTTP 4xx e 5xx). Além disso, o projeto deve suportar execução local isolada com carga de dados fictícios (`seed_demo_offline.py`) para apresentação mesmo sem conexão à internet. | Conferir os manipuladores globais de erro em `backend/app_factory.py` e o procedimento de contingência documentado no `README.md`. |

## 7. Premissas, Restrições e Dúvidas a Esclarecer (Seção 6.8)

### 7.1 Premissas Adotadas
- **P01 (Vínculo Único de Monitoria por Semestre):** assume-se que cada monitor atua em uma única disciplina por período letivo e recebe o código de autorização diretamente do docente titular da matéria.
- **P02 (Identificação Discente):** assume-se que todos os alunos participantes dispõem de número de matrícula institucional (5 a 12 dígitos) e endereço de e-mail ativo ou conta Google para acesso.
- **P03 (Grade Curricular do 1º Período):** as seis disciplinas pré-carregadas na base (`seed.py`) refletem a matriz curricular do 1º período de Engenharia de Software da UNIFSA: Algoritmo e Programação, Arquitetura e Organização de Computadores, Interação Humano-Computador, Introdução à Engenharia de Software, Introdução à Língua Inglesa e Matemática Discreta.

### 7.2 Restrições Técnicas e Operacionais
- **R01 (Infraestrutura Compacta de Hospedagem):** o servidor de demonstração do backend opera em hardware dedicado de baixo consumo (1 GB de RAM, processador ARM de 4 núcleos com Debian Linux e PostgreSQL 17), razão pela qual o pool de conexões do banco e o número de threads do servidor WSGI foram dimensionados de forma enxuta e controlada.
- **R02 (Dependência Externa para Homologação do Portal Gennera):** a autenticação direta com a base do sistema Gennera requer credenciais institucionais restritas à TI da faculdade; por essa restrição, a tela e a rota foram entregues preparadas, utilizando-se o cadastro por matrícula/senha e o login oficial do Google para uso imediato.
- **R03 (Uso Exclusivo de Dados Fictícios em Testes):** em cumprimento às regras éticas da avaliação integradora e à LGPD, as cargas de demonstração e as suítes de testes automatizados utilizam apenas nomes, matrículas e e-mails fictícios.

### 7.3 Dúvidas a Esclarecer com Usuários e Coordenação para a Fase 2
- **D01 (Antecedência Mínima para Cancelamento):** a coordenação deseja manter o cancelamento livre a qualquer momento antes do início da sessão (como funciona na v1.0) ou prefere estipular uma antecedência mínima obrigatória (por exemplo, 2 horas antes)?
- **D02 (Política de Faltas Não Justificadas):** caso um estudante falte a atendimentos confirmados sem cancelar previamente, essa restrição deve ser tratada apenas em orientação verbal pelo monitor ou deve gerar bloqueio temporário automático no sistema?
- **D03 (Múltiplos Monitores na Mesma Disciplina e Horário):** se uma disciplina passar a contar com dois monitores atendendo simultaneamente em laboratórios diferentes, os horários deverão ser vinculados individualmente ao nome de cada monitor no formulário de publicação?
- **D04 (Periodicidade de Relatórios para Bolsas):** qual formato de exportação (planilha CSV ou relatório PDF mensal) é mais adequado para que a coordenação acompanhe o total de atendimentos concluídos por monitor?

## 8. Relação dos Requisitos com as Telas do Protótipo (Seção 6.9)

A tabela a seguir demonstra a correspondência direta entre os requisitos funcionais implementados e as telas reais do sistema Monitora+, comprovando a coerência entre a documentação da Parte A, a lógica de programação da Parte B e a interface avaliada na Parte C (IHC).

| Requisitos Relacionados | Tela ou Componente no Monitora+ | Funcionamento Verificável na Interface |
| --- | --- | --- |
| **RF01, RF02, RF03, RF04, RF05** | **Tela de Login, Cadastro e Modal Google / Gennera** | Formulário lateral com entrada por matrícula ou e-mail e senha, botão Continuar com Google (com etapa complementar de matrícula no primeiro acesso), modal informativo do Gennera, validação de erros abaixo de cada campo e opção Sair no menu superior. |
| **RF07, RF08, RF09, RF10** | **Tela Início e Passo 1 do Agendamento (Lista e Grade Semanal)** | Painel inicial com contador do limite semanal (0 de 4 agendamentos ativos) e próximos horários livres; Passo 1 com barra de busca por atalho `/`, filtro de modalidade (Todas, Presencial, Online), abas por matéria e botão de alternância entre Lista e Grade Semanal. |
| **RF11** | **Passo 2 do Agendamento (Calendário e Faixas Horárias)** | Layout em três colunas apresentando os dados da disciplina e do monitor à esquerda, o calendário mensal no centro (com apenas os dias com vaga habilitados) e os botões das faixas de 40 minutos com contagem de vagas à direita. |
| **RF15, RF16, RF17** | **Passo 3 do Agendamento, Modal de Revisão e Comprovante** | Resumo da sessão selecionada, campo de texto para descrição da dúvida (4 a 180 caracteres), janela modal Confirmar agendamento? para revisão final e cartão de Monitoria confirmada com protocolo `#MON-2026-XXX`, cópia rápida e download do arquivo `.ics`. |
| **RF18, RF19, RF20** | **Aba Meus Agendamentos** | Listagem de reservas do estudante com bloco de data, selo de status (Confirmado, Concluído ou Cancelado), abas de filtro, botão Reagendar (com banner indicando manutenção do protocolo), botão `.ics` e botão Cancelar seguido de aviso com opção Desfazer. |
| **RF12, RF13, RF14, RF20** | **Aba Painel do Monitor** | Visível exclusivamente para usuários com perfil de monitor; apresenta à esquerda a lista de alunos agendados na disciplina (com tópico da dúvida e botão Concluir) e a lista de horários publicados (com botão de exclusão), e à direita o formulário Publicar novo horário protegido pelo código do professor. |
| **RF06, RF21, RF22, RF23, RF24** | **Janela de Configurações (`Alt + ,`) e Ajuda Rápida (FAQ)** | Modal dividido nas abas Geral, Aparência (Claro, Escuro, AAA, cores e tamanho da fonte com selo Salvo na conta), Acessibilidade (daltonismo, dislexia, guia de leitura, foco por teclado, alvos maiores, leitura em voz alta e VLibras), Agenda, Atalhos e Conta e LGPD (exportar JSON e excluir conta). |

## 9. Modelagem do Banco de Dados, Lógica de Programação e Rastreabilidade

### 9.1 Estrutura Relacional do Banco de Dados (PostgreSQL 17)
O esquema do banco de dados é composto por quatro tabelas principais gerenciadas por cinco revisões de migração Alembic (`backend/migrations/versions/`), mantendo integridade referencial, restrições de domínio (`CHECK`) e índices parciais de desempenho:

| Tabela | Chave Primária | Colunas, Restrições e Índices Principais |
| --- | --- | --- |
| **offerings** | `id` (varchar 20) | Armazena as disciplinas ofertadas: `subject`, `short_subject`, `title`, `mode` (Presencial, Online ou Presencial / Online), `location`, `short_location` e `professor_code_hash` (hash bcrypt do código docente, nunca exposto pela API). |
| **users** | `id` (integer) | Armazena estudantes e monitores: `role` (restrito a `student` ou `monitor`), `name`, `ra` (matrícula única), `email` (único, sempre em minúsculas), `password_hash`, `course` (turma do estudante), `offering_id` (chave estrangeira obrigatória quando `role = monitor`), `google_sub` (identificador único OAuth), `avatar_url`, `preferences` (JSONB), `preferences_updated_at`, `token_version` (inteiro para revogação imediata de JWT no logout) e `created_at`. |
| **slots** | `id` (integer) | Armazena os horários de 40 minutos publicados pelos monitores: `offering_id` (FK), `created_by` (FK para `users.id`), `date`, `start_time`, `end_time`, `capacity` (restrito entre 1 e 15 vagas), `deleted_at` (data de exclusão lógica) e `created_at`. Possui índice único parcial impedindo dois horários ativos da mesma disciplina na mesma data e hora inicial. |
| **bookings** | `id` (integer) | Armazena os agendamentos realizados: `protocol` (único, gerado pela sequência `booking_protocol_seq` no padrão `#MON-AAAA-NNN`), `student_id` (FK com exclusão em cascata para LGPD), `slot_id` (FK com restrição de integridade), `topic` (4 a 180 caracteres), `status` (`Confirmado`, `Concluído` ou `Cancelado`) e `created_at`. Possui índice único parcial impedindo duas reservas confirmadas do mesmo aluno no mesmo horário. |

### 9.2 Aplicação da Lógica de Programação (Python, SQL e JavaScript)
A codificação do projeto aplica estruturas de controle, estruturas de dados, modularização e algoritmos de validação distribuídos entre o servidor e o navegador:

1. **Validação completa por dicionário de erros (`dict` em Python):** nos serviços de cadastro (`AuthService.register`), publicação de horários (`SlotService.publish`) e criação de reserva (`ScheduleService.create`), o código percorre todas as regras de validação acumulando cada falha em um dicionário indexado pelo nome do campo. Se houver qualquer inconsistência, lança a exceção `ServiceError` com status HTTP 422, permitindo que a interface marque todos os campos incorretos de uma só vez.
2. **Controle de concorrência e prevenção de impasse (locks em ordem fixa no PostgreSQL):** para impedir que dois cliques simultâneos ocupem a mesma última vaga ou criem conflito de horário para o mesmo estudante, o serviço `ScheduleService` aplica uma ordem fixa de bloqueio dentro da transação: primeiro adquire uma trava consultiva por usuário (`pg_advisory_xact_lock`), depois bloqueia a linha do agendamento (quando existente) e por fim trava as linhas dos horários (`SELECT ... FOR UPDATE`, ordenadas pelo menor identificador durante o reagendamento).
3. **Máquina de estados com conjuntos (`set` em Python):** as permissões de mudança de status em `backend/api/schedules/services.py` são verificadas por pertinência aos conjuntos `OWNER_TRANSITIONS` e `MONITOR_TRANSITIONS`, bloqueando qualquer transição inválida com código HTTP 403 ou 409.
4. **Limitador de tentativas por janela de tempo (`deque` e `Lock` em Python):** a classe `_RateLimiter` em `backend/api/common.py` utiliza filas de dupla extremidade para registrar o instante das requisições de autenticação por endereço IP e por identificador de usuário, descartando registros antigos fora da janela de 60 segundos e bloqueando excessos com resposta JSON 429 e cabeçalho `Retry-After`.
5. **Agregação de vagas e montagem da grade no cliente e no servidor:** no backend, as consultas de disciplinas e horários utilizam expressões de tabela comuns (CTEs) para filtrar horários futuros ativos e somar reservas confirmadas em uma única passagem pelo banco; no frontend (`app.js`), os registros recebidos alimentam as funções que montam a matriz da grade semanal (4 faixas por 5 dias úteis), os dias clicáveis do calendário mensal e a filtragem textual sem acentos.

### 9.3 Matriz de Rastreabilidade (Requisitos, Módulos, Código e Testes)

| Módulo do Sistema | Requisitos e Regras Vinculados | Arquivos de Implementação | Testes Automatizados de Verificação |
| --- | --- | --- | --- |
| **Módulo 01: Autenticação, Conta e LGPD** | RF01 a RF06, RN01 a RN04, RNF01, RNF02, RNF07 | `backend/api/auth/routes.py`, `backend/api/auth/services.py`, `backend/api/auth/guards.py`, `api.js` | `backend/tests/test_backend.py` (cadastro, login, Google OAuth e exclusão de conta) e `test_security_and_regressions.py` (revogação no logout, senha mínima, bloqueio de conflito OAuth e limite de taxa 429) |
| **Módulo 02: Catálogo, Busca e Grade** | RF07 a RF11, RN05, RN06, RNF04, RNF06 | `backend/api/offerings/services.py`, `backend/api/slots/services.py`, `app.js`, `index.html` | `backend/tests/test_backend.py` (listagem de disciplinas e saldo de vagas) e `tests/e2e.rc1.cjs` (busca por teclado, filtros, grade semanal e calendário) |
| **Módulo 03: Painel do Monitor e Oferta** | RF12 a RF14, RN07, RN08 | `backend/api/slots/routes.py`, `backend/api/slots/services.py`, `backend/api/schedules/services.py` | `backend/tests/test_backend.py` (publicação com código docente, isolamento entre monitores de matérias distintas e bloqueio de exclusão com reserva ativa) e `tests/frontend.e2e.cjs` |
| **Módulo 04: Agendamento e Comprovante** | RF15 a RF17, RN09 a RN12, RNF03 | `backend/api/schedules/routes.py`, `backend/api/schedules/services.py`, `app.js` | `backend/tests/test_backend.py` (criação de reserva, choque de horário, lotação máxima e concorrência) e `test_security_and_regressions.py` (teto de 4 reservas ativas, bloqueio de autoagendamento do monitor e geração de arquivo `.ics`) |
| **Módulo 05: Ciclo de Vida e Reagendamento** | RF18 a RF20, RN13, RN14 | `backend/api/schedules/routes.py`, `backend/api/schedules/services.py`, `app.js` | `backend/tests/test_backend.py` (reagendamento mantendo protocolo, cancelamento, conclusão pelo monitor e reversão de status) e `test_security_and_regressions.py` (bloqueio em horários passados) |
| **Módulo 06: Acessibilidade e Preferências** | RF21 a RF24, RNF05, RNF06, RNF08 | `backend/api/prefs/routes.py`, `backend/api/prefs/services.py`, `app.js`, `styles.css`, `mobile.css` | `backend/tests/test_backend.py` (persistência e limpeza de preferências), `tests/api.test.cjs` (5 testes unitários do cliente HTTP) e `tests/e2e.rc1.cjs` (temas, F5, teclado, marcos ARIA e responsividade móvel) |
