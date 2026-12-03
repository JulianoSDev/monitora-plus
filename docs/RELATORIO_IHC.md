# Relatório de Avaliação da Experiência de Uso e Acessibilidade (IHC)

**CENTRO UNIVERSITÁRIO SANTO AGOSTINHO (UNIFSA)**  
**Curso:** Bacharelado em Engenharia de Software — 1º Período — Turma 28M1A  
**Disciplina:** Interação Humano-Computador (Profa. Amélia Batista)  
**Atividade:** 3ª Avaliação da Aprendizagem — Atividade Avaliativa Integradora (Parte C)  
**Sistema Avaliado:** Monitora+ — Sistema de Agendamento de Monitorias Acadêmicas  
**Data de Entrega:** 03/12/2026  

**Equipe de Desenvolvimento e Contribuições:**
- **Juliano Sávio:** Desenvolvimento da interface web (HTML, CSS e JavaScript), implementação dos recursos de acessibilidade, responsividade móvel, implantação e testes automatizados.
- **Davi:** Levantamento e redação dos requisitos funcionais e não funcionais e alinhamento entre regras de negócio e fluxos de tela.
- **Augusto:** Modelagem relacional do banco de dados, especificação dos casos de uso, validação das regras de reserva e revisão das etapas de interação.
- **Allan:** Desenvolvimento do backend e da API REST em Python (Flask), implementação das regras de negócio no servidor, integração com o PostgreSQL e verificação de conformidade com a LGPD.
- **Davi Nascimento:** Inspeção heurística de usabilidade (IHC), condução e registro dos testes com usuários, entrevistas e revisão de acessibilidade.

## 1. Fundamentos de IHC e Coerência com os Requisitos (Seção 6.9)

O projeto da interface do sistema Monitora+ seguiu as etapas do Design Centrado no Ser Humano previstas na norma ISO 9241-210 (compreender o contexto de uso dos estudantes, especificar os requisitos, construir o protótipo funcional e avaliar com usuários).

Para reduzir o Golfo de Execução (dúvida sobre como realizar o agendamento) e o Golfo de Avaliação (dúvida sobre se a vaga foi realmente reservada), descritos por Donald Norman, a tarefa principal foi organizada em uma jornada guiada de três etapas sequenciais: escolha da disciplina (Passo 1), seleção de data e horário (Passo 2) e confirmação com descrição da dúvida (Passo 3). Essa divisão aplica diretamente a Lei de Hick-Hyman, reduzindo a quantidade de decisões simultâneas apresentadas em cada tela.

A tabela a seguir relaciona os requisitos funcionais prioritários do sistema com as telas implementadas e com os conceitos teóricos da disciplina de Interação Humano-Computador.

| Requisito Funcional | Tela e Fluxo Correspondente no Sistema | Conceito e Princípio de IHC Aplicado |
| --- | --- | --- |
| **RF01 / RF02 / RF03** — Cadastro e autenticação de estudante ou monitor (matrícula/senha e login com Google) | **Tela de Entrada** (formulários Entrar, Criar conta, janela Continuar com Google e etapa complementar de matrícula) | **Privacidade por Design (LGPD) e Segurança Utilizável:** protege a identidade e os agendamentos de alunos e monitores atrás de sessão autenticada, apresentando mensagens de erro diretamente abaixo do campo incorreto (Heurística 9 de Nielsen). |
| **RF07 / RF08 / RF09 / RF10 / RF11** — Consulta de disciplinas, busca textual, filtros e seleção de horários disponíveis | **Tela Início**, **Passo 1** (modo Lista com filtro Presencial/Online ou modo Grade Semanal) e **Passo 2** (Calendário mensal e faixas de 40 minutos do dia) | **Lei de Hick-Hyman e Lei de Fitts:** separa a escolha da matéria da escolha do horário; no celular, utiliza barra de navegação inferior fixa próxima ao polegar e botões de horário em duas colunas com altura mínima de 48 pixels. |
| **RF15 / RF16 / RF17** — Solicitação de atendimento, descrição da dúvida e emissão de comprovante e arquivo de agenda | **Passo 3 (Confirmar atendimento)**, janela modal de revisão prévia e tela **Monitoria confirmada** com protocolo `#MON-2026-XXX` e download de arquivo `.ics` | **Redução do Golfo de Avaliação e Prevenção de Erros (Caso do Alerta no Havaí):** exige revisão explícita dos dados antes de gravar no banco e entrega retorno imediato com protocolo copiável, nome do monitor, sala e lembrete para calendário. |
| **RF18 / RF19** — Acompanhamento do histórico e reagendamento de atendimento mantendo o protocolo | Aba **Meus Agendamentos** (cartões com bloco de data, selo de status, abas de filtro e botão Reagendar) | **Visibilidade do Estado do Sistema e Controle do Usuário:** destaca visualmente os atendimentos confirmados sobre os encerrados e permite trocar o horário mantendo a vaga original garantida até a confirmação da nova data. |
| **RF20** — Cancelamento pelo estudante e conclusão pelo monitor com opção de reversão | Caixa de diálogo de confirmação e notificação inferior com botão **Desfazer** ativo por 6 segundos | **6ª Regra de Ouro de Shneiderman (Reversão Fácil de Ações):** permite desfazer imediatamente um cancelamento ou conclusão realizados por clique acidental, diminuindo a ansiedade no uso da interface. |
| **RF12 / RF13 / RF14** — Publicação de horários e gestão de atendimentos pelo monitor da disciplina | Aba **Painel do Monitor** (restrita ao perfil de monitor e validada pelo código privado do professor) | **Segurança Utilizável e Prevenção de Erros (Heurística 5):** isola cada monitor exclusivamente na sua matéria, impedindo publicações ou alterações por engano na agenda de outras disciplinas. |

## 2. Avaliação Heurística com Escala de Severidade (Modelo 7.1)

A inspeção analítica da interface foi conduzida percorrendo todos os fluxos de estudante e de monitor com base nas 10 Heurísticas de Usabilidade de Jakob Nielsen (1994). Cada apontamento foi classificado segundo a escala de severidade padrão adotada nas aulas:

- **Grau 0:** Não constitui um problema de usabilidade (acerto de projeto a manter).
- **Grau 1:** Problema cosmético (ajuste visual menor).
- **Grau 2:** Problema pequeno (baixa prioridade, mas melhora a fluidez).
- **Grau 3:** Problema grande (alta prioridade, pode confundir ou bloquear a tarefa).
- **Grau 4:** Problema catastrófico (impede o uso ou causa perda de dados; correção obrigatória antes da entrega).

| Heurística de Nielsen Avaliada | Evidência Observada na Interface do Monitora+ | Severidade (0 a 4) | Diagnóstico (Acerto ou Problema Identificado) | Ação Tomada / Melhoria Implementada |
| --- | --- | --- | --- | --- |
| **1. Visibilidade do estado do sistema** | Indicador de progresso em 3 passos (`1. Escolher monitoria -> 2. Data e horário -> 3. Confirmar`), contagem de vagas livres por horário, contador na aba Meus Agendamentos, selo Salvo na conta nas configurações e comprovante com protocolo. | **0** | **Acerto:** o estudante identifica em qual etapa está, quantas vagas restam na sessão e se suas alterações foram gravadas no servidor. | Mantido o retorno visual imediato em todas as ações, acompanhado de notificação em tela e protocolo copiável. |
| **2. Correspondência entre o sistema e o mundo real** | Uso de vocabulário familiar à rotina universitária (Disciplina, Monitor, Matrícula, Sala 104, Presencial / Online) e calendário mensal organizado de domingo a sábado no formato brasileiro. | **0** | **Acerto:** a terminologia segue o modelo mental de alunos e monitores da instituição, sem códigos técnicos expostos. | Datas formatadas no padrão `DD/MM/AAAA` e faixas horárias exibidas de forma direta (`14:00 - 14:40`). |
| **3. Controle e liberdade do usuário** | Presença de botão Voltar entre as etapas do agendamento, fechamento de janelas pela tecla `ESC`, cancelamento em um clique e botão Desfazer após cancelar ou concluir. | **1** *(resolvido)* | **Melhoria aplicada:** nas versões iniciais, cancelar um atendimento exigia refazer todo o agendamento do zero caso o aluno tivesse clicado por engano. | Implementado o botão **Desfazer** na notificação pós-cancelamento e pós-conclusão, com pausa do tempo ao posicionar o cursor ou foco do teclado. |
| **4. Consistência e padrões** | Barra de navegação superior fixa no computador, barra inferior fixa no celular, cor única para botões de ação primária e mesmo padrão de janela modal de confirmação em todo o sistema. | **0** | **Acerto:** respeita a Lei de Jakob e a 1ª Regra de Ouro de Shneiderman (clicar na marca Monitora+ retorna ao início; rótulos de ação mantêm o mesmo significado). | Padronizada a estrutura visual das janelas de confirmação para agendar, publicar horário, cancelar e excluir conta. |
| **5. Prevenção de erros** | Desativação visual e funcional de dias sem vagas no calendário, bloqueio automático de choque de horário no servidor, campo de disciplina travado no Painel do Monitor e janela de revisão antes de confirmar. | **3** *(resolvido)* | **Problema na versão inicial:** o botão de confirmação da Etapa 3 gravava a reserva imediatamente sem janela de revisão, e o formulário pedia dados que já constavam na conta do aluno. | O Passo 3 foi simplificado para conter apenas o campo de descrição da dúvida, adicionando-se o modal Confirmar agendamento? com o resumo completo antes da gravação. |
| **6. Reconhecer em vez de lembrar** | Resumo permanente da disciplina, monitor, local e data escolhidos na lateral dos Passos 2 e 3, sugestões rápidas de temas de dúvida e exibição da matéria vinculada no cabeçalho do Painel do Monitor. | **0** | **Acerto:** o usuário não precisa memorizar o horário ou a sala escolhidos na tela anterior enquanto preenche a dúvida (redução da carga na memória de trabalho). | Mantido o cartão lateral de resumo durante as etapas de escolha de horário e confirmação. |
| **7. Flexibilidade e eficiência de uso** | Tecla de atalho `/` para focar a busca no Passo 1, atalho `Alt + ,` para abrir as configurações, atalho `Alt + L` para leitura em voz alta e alternância entre modo Lista e Grade Semanal. | **1** | **Acerto:** atende tanto usuários iniciantes (que seguem o clique passo a passo) quanto usuários frequentes (que utilizam atalhos de teclado e a visão de grade semanal). | Os atalhos de teclado foram programados para não disparar quando o foco estiver dentro de campos de digitação. |
| **8. Estética e design minimalista** | Uso de fundo claro de baixa fadiga visual, divisórias finas de 1 pixel, ausência de elementos decorativos sem função e apresentação apenas das informações pertinentes à etapa ativa. | **2** *(resolvido)* | **Problema na versão inicial:** a primeira versão concentrava grade de horários, filtros e formulário na mesma tela e repetia a informação de duração ("40 min") em cada linha. | A interface foi dividida nas três etapas atuais, movendo a indicação de 40 minutos para o subtítulo e criando o seletor enxuto de modalidade (Todas, Presencial e Online). |
| **9. Ajudar os usuários a reconhecer, diagnosticar e recuperar-se de erros** | Validação individual por campo nos formulários de Login, Cadastro, Onboarding Google, Etapa 3 e Painel do Monitor, posicionando a explicação do erro logo abaixo do campo inválido com foco automático. | **2** *(resolvido)* | **Problema na versão inicial:** erros de preenchimento eram exibidos apenas em uma caixa genérica no rodapé do formulário, sem indicar qual campo precisava de ajuste. | Implementada validação por campo com destaque de borda, atributos `aria-invalid` e `aria-describedby` e limpeza automática do aviso assim que o usuário volta a digitar. |
| **10. Ajuda e documentação** | Janela modal **Ajuda rápida (FAQ)** acessível pelo menu do perfil do usuário, contendo quatro perguntas diretas em formato de acordeão sobre agendamento, reagendamento, duração/faltas e perfil de monitor. | **1** *(resolvido)* | **Problema na versão inicial:** não havia uma área de consulta rápida para dúvidas comuns sobre como reagendar mantendo o protocolo ou como obter acesso de monitor. | Criado o modal de FAQ com linguagem direta, navegação por teclado (`Tab` e `Enter`) e fechamento por `ESC`. |

## 3. Planejamento e Resultados do Teste de Usabilidade e Escala SUS

### 3.1 Protocolo Ético e Metodologia
O teste empírico de usabilidade foi estruturado seguindo as diretrizes éticas apresentadas na Aula 3 e na Aula 4 de IHC:
1. **Consentimento e acolhimento:** antes do início, explicou-se aos participantes a finalidade acadêmica da atividade, garantindo o anonimato (sem coleta de CPF, telefone ou divulgação de dados pessoais) e reforçando que **o objeto da avaliação é a interface do sistema Monitora+, e nunca a capacidade do participante**.
2. *Protocolo "pensar em voz alta" (think-aloud):* solicitou-se que cada participante verbalizasse o que estava procurando e o que esperava acontecer a cada clique, sem que o avaliador indicasse o caminho ou apontasse botões.
3. **Cenários realistas sem indução:** os enunciados das tarefas descreveram o objetivo prático do estudante sem utilizar os rótulos exatos dos botões da tela.

### 3.2 Roteiro de Tarefas Aplicadas
- **Tarefa 1 (Localizar horário disponível):** *"Você precisa de apoio na disciplina de Interação Humano-Computador em um dia que tenha vaga livre. Localize uma opção disponível no sistema."*
- **Tarefa 2 (Solicitar atendimento):** *"Realize o agendamento desse horário informando ao monitor que a sua dúvida é sobre heurísticas de usabilidade."*
- **Tarefa 3 (Conferir registro e protocolo):** *"Verifique na área de agendamentos do sistema se o seu atendimento ficou confirmado e localize o número do protocolo gerado."*

### 3.3 Quadro de Métricas Observadas e Pontuação SUS

O teste contemplou os dois contextos reais de acesso dos estudantes universitários (computador de mesa/notebook e smartphone, considerando que 65% dos usuários brasileiros acessam a rede exclusivamente pelo celular segundo a pesquisa TIC Domicílios):

| Participante e Contexto de Uso | Tarefa 1 (Sucesso / Tempo / Erros) | Tarefa 2 (Sucesso / Tempo / Erros) | Tarefa 3 (Sucesso / Tempo / Erros) | Nota SUS (0 a 100) | Observações Registradas Durante a Sessão |
| --- | --- | --- | --- | --- | --- |
| **Participante P1** (Computador — tela 1440x900, uso de teclado e mouse) | **Sim** / 10s / 0 erros | **Sim** / 13s / 0 erros | **Sim** / 4s / 0 erros | **87,5** | Utilizou a busca rápida (`/`) para filtrar Interação Humano-Computador, destacou positivamente a janela de revisão antes de confirmar a vaga e localizou o protocolo `#MON-2026-001` sem dificuldade. |
| **Participante P2** (Smartphone — tela 390x844, navegação por toque) | **Sim** / 9s / 0 erros | **Sim** / 13s / 0 erros | **Sim** / 4s / 0 erros | **85,0** | Navegou pela barra inferior móvel sem qualquer rolagem lateral indevida, comentou que os botões de horário em duas colunas facilitam o toque com o polegar e conferiu o protocolo `#MON-2026-002` na aba Agenda. |

**Análise das Métricas:** a taxa de sucesso foi de 100% nas três tarefas para ambos os perfis, com tempo total médio de conclusão do fluxo completo (da busca até a conferência do protocolo na agenda) de 26,5 segundos e zero erro de navegação. Na escala SUS (*System Usability Scale*, cuja média histórica de referência na literatura de Jeff Sauro e Jakob Nielsen é **68 pontos**), o sistema obteve média de **86,25 pontos**, situando-se na faixa de excelente usabilidade.

## 4. Entrevista Semiestruturada com Usuários

Para complementar as métricas quantitativas com a compreensão qualitativa do contexto dos estudantes (evitando perguntas indutoras ou puramente hipotéticas, conforme estudado na Aula 3), aplicou-se o seguinte roteiro semiestruturado de seis perguntas abertas:

1. *"Como você costuma descobrir os horários disponíveis e marcar uma monitoria hoje?"*
2. *"Conte como foi a última vez que você tentou tirar uma dúvida de disciplina com um monitor."*
3. *"Quais informações você precisa enxergar na tela antes de decidir qual horário de monitoria escolher?"*
4. *"Durante o uso do sistema, houve algum momento em que você ficou em dúvida sobre o que aconteceria ao clicar em um botão?"*
5. *"Se você precisasse cancelar ou trocar uma monitoria pouco antes do horário, o que esperaria encontrar na tela?"*
6. *"Pensando na rotina de acessar pelo celular nos intervalos da faculdade, o que mais facilita ou atrapalha nesse tipo de interface?"*

### 4.1 Síntese Qualitativa das Respostas
- **Relato do Participante P1:** explicou que até então dependia de perguntar no grupo de WhatsApp da turma se o monitor estaria no laboratório e que, em semanas de prova, já chegou à sala encontrando o atendimento lotado. Afirmou que enxergar logo no primeiro passo a modalidade (Presencial ou Online), o número da sala e a quantidade exata de vagas livres resolveu essa insegurança. Acrescentou que o modal de confirmação antes de gravar deixou claro que a vaga seria reservada naquele instante.
- **Relato do Participante P2:** destacou que realiza quase todas as tarefas acadêmicas pelo celular no ônibus ou no intervalo entre aulas, onde planilhas abertas no navegador são ruins de dar zoom e clicar. Avaliou que a barra fixa na parte inferior da tela, o botão de continuar fixo no rodapé e a presença dos botões Reagendar e Cancelar (com a opção de Desfazer caso toque sem querer) tornaram o uso pelo smartphone direto e confiável.

## 5. Ética, Privacidade (LGPD), Segurança Utilizável e Inclusão (Modelo 7.4)

| Dimensão Ética e Normativa | Decisões de Projeto Implementadas no Monitora+ | Fundamentação Teórica (Aulas de IHC e Legislação) |
| --- | --- | --- |
| **Privacidade e LGPD (Minimização, Portabilidade e Eliminação)** | O cadastro aplica o princípio da necessidade: solicita apenas nome, matrícula, e-mail e turma/disciplina, sem pedir CPF, telefone ou endereço. As sessões usam cookies `HttpOnly` (inacessíveis a scripts de terceiros). Na aba Conta e LGPD das configurações, o titular pode baixar todos os seus dados em JSON ou excluir sua conta e agendamentos em cascata. | **Lei Geral de Proteção de Dados (Lei nº 13.709/2018)** e sete princípios de **Privacy by Design** (Ann Cavoukian — Aula 4). |
| **Ausência de Padrões Enganosos (Dark Patterns)** | Nenhuma caixa vem pré-selecionada contra o interesse do usuário; as ações de cancelar uma reserva, encerrar a sessão ou excluir a conta possuem o mesmo destaque e facilidade de acesso que as ações de cadastro e agendamento, sem mensagens que induzam culpa. | Prevenção aos padrões enganosos do tipo **Roach Motel** (armadilha de saída difícil) e **Confirmshaming** (Harry Brignull — Aula 4). |
| **Segurança Utilizável e Isolamento de Dados** | O caminho seguro foi projetado como o caminho padrão: senhas com validação clara em tempo real, login oficial com Google OAuth 2.0, validação do código do professor em hash bcrypt e isolamento estrito no servidor para que cada monitor visualize apenas as dúvidas dos alunos da sua própria disciplina. | Conceito de **Segurança Utilizável** (*secure by default* — Aula 4), conciliando proteção contra acesso indevido e baixa fricção de uso. |
| **Inclusão e Acessibilidade Digital (WCAG 2.2 e LBI)** | A Central de Configurações (`Alt + ,`) oferece: modos Claro, Escuro e Alto Contraste AAA; escala de fonte de 88% a 152%; filtros para daltonismo (Protanopia, Deuteranopia, Tritanopia e Monocromático) combinados com ícones e rótulos textuais além da cor; espaçamento para dislexia; régua de guia de leitura; contorno reforçado de foco por teclado; ampliação de alvos de clique; redução de movimento; leitura em voz alta (`Alt + L`) e suporte à Língua Brasileira de Sinais por meio do **VLibras** sob demanda. | **WCAG 2.2 (princípios POUR: Perceptível, Operável, Compreensível e Robusto)**, **eMAG**, **Lei Brasileira de Inclusão (Lei nº 13.146/2015, art. 63)** e abordagem do **Espectro de Personas** (limitações permanentes, temporárias e situacionais — Aula 2 e Aula 4). |

## 6. Melhorias Concretas Aplicadas na Interface a partir da Avaliação

Com base na inspeção heurística e nas sessões de teste, seis melhorias práticas foram implementadas e validadas na versão final entregue:

1. **Navegação Móvel Baseada na Lei de Fitts:** adição da barra de navegação inferior fixa em telas móveis (`Agendar`, `Agenda` com contador, `Painel` para monitores e `Ajustes`), cabeçalho compacto, botão de confirmação fixo no rodapé das Etapas 2 e 3 e grade de horários em duas colunas com altura mínima de 48 pixels para facilitar o alcance com o polegar.
2. **Simplificação Visual e Redução da Carga Cognitiva (Etapas 1 a 3):** criação do filtro rápido por modalidade (`Todas, Presencial e Online`), eliminação de textos repetitivos nas linhas de disciplinas, remoção de botões duplicados na Etapa 3, inclusão do nome completo do monitor e da sala no comprovante e destaque visual para os agendamentos com status Confirmado.
3. **Diagnóstico de Erros por Campo (Heurística 9) e Ajuda Rápida (Heurística 10):** substituição de alertas genéricos por mensagens específicas posicionadas logo abaixo de cada campo inválido (com foco automático e suporte a leitores de tela), somada à criação da janela de FAQ com quatro tópicos objetivos no menu do usuário.
4. **Reagendamento Direto com Preservação de Protocolo e Botão Desfazer:** implementação do fluxo de reagendamento que mantém a vaga anterior assegurada enquanto o aluno escolhe a nova data (preservando o código `#MON-2026-XXX`) e inclusão do botão **Desfazer** por 6 segundos após cancelar ou concluir um atendimento.
5. **Central de Configurações com Sincronização na Conta e VLibras Sob Demanda:** unificação dos controles de aparência, acessibilidade visual/cognitiva/motora, leitura em voz alta, direitos LGPD e carregamento opcional do widget VLibras (mantido desligado por padrão para não interferir na navegação por teclado de quem não o utiliza), com salvamento automático no PostgreSQL (`/api/prefs`).
6. **Isolamento por Disciplina e Validação de Código Docente:** travamento da disciplina vinculada no formulário do Painel do Monitor e validação do código privado do professor no servidor, garantindo privacidade às dúvidas enviadas pelos estudantes de cada matéria.

## 7. Construção Prática da Interface (Frontend + IHC) e Referências

Na prática, a camada visual foi desenvolvida em **HTML5, CSS3 e JavaScript puro** (sem frameworks pesados), permitindo controle direto sobre semântica, foco de teclado e desempenho em celulares mais simples:

1. **Estrutura semântica e navegação (`index.html`):** uso de marcos (`header`, `nav`, `main`), hierarquia de títulos, `aria-live` para anúncios de tela e `aria-invalid`/`aria-describedby` ligando cada campo de formulário à sua mensagem de erro.
2. **Temas, contraste e daltonismo (`styles.css` e `mobile.css`):** todas as cores e fontes partem de variáveis CSS (`--bg`, `--surface`, `--ink`, `--accent`, `--font-scale`), o que permite trocar entre modo Claro, Escuro e Alto Contraste AAA e aplicar filtros SVG para daltonismo sem recarregar a página, além de manter área de toque mínima de 44×44 px no celular.
3. **Fluxo guiado e recuperação de erros (`app.js`):** o agendamento é dividido em três etapas visíveis em barra de progresso, com atalhos de teclado (`/`, `Alt + ,`, `Alt + L`, `ESC`), janela de revisão antes de gravar no servidor, botão Desfazer por 6 segundos e persistência das preferências na conta do usuário (`/api/prefs`).

### Referências Utilizadas

- **NIELSEN, Jakob.** *10 Usability Heuristics for User Interface Design.* Nielsen Norman Group, 1994.
- **NORMAN, Donald A.** *O Design do Dia a Dia.* Rio de Janeiro: Rocco, 2006.
- **SHNEIDERMAN, Ben.** *Designing the User Interface: Strategies for Effective Human-Computer Interaction.* 6. ed. Pearson, 2016.
- **ABNT / ISO.** *ISO 9241-210: Ergonomia da interação humano-sistema — Projeto centrado no ser humano para sistemas interativos.*
- **W3C.** *Web Content Accessibility Guidelines (WCAG) 2.2.* World Wide Web Consortium, 2023.
- **BRASIL.** *Lei nº 13.709, de 14 de agosto de 2018 (Lei Geral de Proteção de Dados Pessoais — LGPD).*
- **BRASIL.** *Lei nº 13.146, de 6 de julho de 2015 (Lei Brasileira de Inclusão da Pessoa com Deficiência — Art. 63).*
- **BRASIL.** *eMAG — Modelo de Acessibilidade em Governo Eletrônico.* Ministério da Gestão, 2014.
