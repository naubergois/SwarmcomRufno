# OpenClaw & Swarms: Construindo Exércitos de Agentes Self-Hosted

## Do gateway multi-canal à orquestração inteligente com Ruflo e LangGraph

---

*Este livro foi produzido por um swarm de 10 agentes de IA, coordenados pela Queen Coordinator, cada um especializado em uma etapa da produção — da pesquisa à revisão final. O resultado é uma obra que não apenas explica o conceito de swarms, mas foi escrita por um deles.*

---

# Prefácio: O Método do Swarm

## Como 10 agentes escreveram este livro

Você está prestes a ler um livro que é, ele mesmo, uma demonstração prática do que ensina. Cada capítulo foi planejado, pesquisado, escrito, revisado e formatado por um time de 10 agentes de IA especializados — um swarm coordenado que trabalhou em conjunto para produzir esta obra.

### A origem do método

Tudo começou com uma pergunta: *"Se swarms de agentes são tão poderosos, por que não usar um para escrever o livro sobre eles?"*

A resposta foi a criação deste swarm de escrita — uma equipe virtual onde cada agente tem um papel definido, ferramentas específicas e um propósito claro. Nenhum agente tenta fazer tudo sozinho. Cada um é excelente em sua especialidade.

### Os 10 agentes deste swarm

| Papel | Agente | Modelo | Responsabilidade |
|---|---|---|---|
| **Coordenação** | Queen Coordinator | GPT-4o | Define o outline, coordena os workers, garante coerência |
| **Pesquisa** | Research Scout | Claude 3 Haiku | Busca fatos sobre OpenClaw, Ruflo, LangGraph |
| **Arquitetura** | Systems Architect | Claude 3 Sonnet | Desenha topologias, memória, bindings, isolamento |
| **Narrativa** | Intro & Narrative Writer | GPT-4o-mini | Escreve prosa clara com exemplos práticos |
| **Gateway** | Gateway Specialist Writer | Claude 3 Sonnet | Explica canais, fluxo de mensagens, onboarding |
| **Roteamento** | Multi-Agent Routing Writer | GPT-4o-mini | Detalha agentId, bindings, workspaces |
| **Orquestração** | Swarm Orchestration Writer | Claude 3 Sonnet | Conecta OpenClaw a Ruflo/LangGraph |
| **Memória** | Memory & MCP Writer | GPT-4o-mini | Cobre sessões, QMD, skills, MCP |
| **Segurança** | Security Hardener Writer | Claude 3 Haiku | Foca em sandbox, allowlists, Docker |
| **Edição** | Chief Editor | Claude 3 Sonnet | Monta o livro final, corrige inconsistências |

### Como o swarm trabalhou

O processo seguiu a topologia **hierarchical** que você aprenderá no Capítulo 4:

1. **Queen** recebeu a missão: "Produza um livro técnico completo sobre OpenClaw e Swarms"
2. **Queen** decompôs a tarefa em 8 capítulos + apêndices
3. **Research Scout** buscou informações técnicas atualizadas
4. **Systems Architect** definiu a arquitetura de referência
5. **6 escritores especializados** produziram cada capítulo
6. **Chief Editor** unificou o tom, corrigiu inconsistências e montou o livro final

Cada agente trabalhou com ferramentas específicas (web search, text editor, style guide) e memória compartilhada via vetores — exatamente como descrito no Capítulo 5.

### O que você vai aprender

Este livro não é apenas teoria. É um guia prático para construir seu próprio exército de agentes — do primeiro `npm install` a um sistema multi-canal, multi-agente rodando em produção com segurança e escalabilidade.

Ao final, você terá não apenas conhecimento, mas um sistema funcional que pode ser adaptado para suas necessidades: suporte ao cliente, automação de documentos, análise de dados, ou qualquer outra tarefa que exija coordenação entre múltiplos agentes de IA.

Bem-vindo ao futuro da automação inteligente. Ele é self-hosted, ele é escalável, e ele começa aqui.

---

*— Queen Coordinator e o Swarm de Escrita*

---

# Sumário

**Prefácio: O Método do Swarm**
Como 10 agentes escreveram este livro

**Capítulo 1. O que é o OpenClaw e por que importa**
- O problema que o OpenClaw resolve
- A arquitetura em três camadas
- Instalação: seu primeiro bot em 5 minutos
- Por que isso importa para arquitetos de IA

**Capítulo 2. Gateway, canais e o fluxo de uma mensagem**
- Onboarding: seu primeiro contato com o Gateway
- O Dashboard Local
- Adicionando Canais
- O Caminho de uma Mensagem
- Depuração com Logs

**Capítulo 3. Multi-agent routing: personas, workspaces e bindings**
- A trindade do roteamento
- Bindings determinísticos
- Workspaces
- Skills: substituição, não merge
- Sandbox e tool control por agente

**Capítulo 4. Swarm: Ruflo, LangGraph e coordenação de times de agentes**
- O que é um swarm?
- Topologias de swarm
- O padrão queen/workers
- Combinando OpenClaw + Ruflo
- Segurança em swarms

**Capítulo 5. Memória, sessões, skills e MCP**
- Sessões por agente
- Memory Wiki (QMD)
- Skills na prática
- MCP: a ponte para o mundo real
- Memória vetorial no swarm

**Capítulo 6. Segurança, sandbox e isolamento**
- Princípio do menor privilégio
- agent-to-agent messaging
- Sandbox por agente
- Tool allow/deny lists
- Docker isolation
- Boas práticas de operação

**Capítulo 7. Receitas práticas: do zero ao swarm de produção**
- Instalação e configuração do gateway
- Criando três agentes
- Configurando bindings
- Inicializando o swarm Ruflo
- Conectando OpenClaw ao Ruflo
- Testando o fluxo completo
- Isolamento com Docker

**Capítulo 8. Estudos de caso e anti-padrões**
- Assistente Familiar no WhatsApp
- Coding Agent no Discord
- Deep-Work no Telegram com Swarm
- Swarm de Documentação Técnica
- Anti-padrões: o que NÃO fazer

**Apêndice A: Glossário OpenClaw/Swarm**

**Apêndice B: Tabela dos 10 Agentes deste Swarm**

**Conclusão e Próximos Passos**

---

# Capítulo 1. O que é o OpenClaw e por que importa

Você já usou ChatGPT, Claude ou Gemini. Eles funcionam — até o momento em que você precisa de algo que eles não entregam: controle sobre seus dados, latência previsível, integração com canais específicos, ou um agente que execute tarefas complexas sem depender de uma plataforma fechada.

O OpenClaw resolve isso. Ele é um **gateway self-hosted** — um servidor que você roda na sua máquina — que conecta aplicativos de chat (WhatsApp, Telegram, Discord, Slack, Signal, iMessage, Matrix, Teams) a agentes de inteligência artificial. Em vez de conversar com um chatbot genérico numa interface web, você conversa com **seus** agentes, nos **canais que você escolher**, com **suas regras**.

Pense no OpenClaw como uma central telefônica. As chamadas (mensagens) chegam de diferentes linhas (canais) e a central as encaminha para o ramal certo (agente). Você decide quem atende o quê.

## O problema que o OpenClaw resolve

Plataformas como ChatGPT e Claude.ai são ótimas para testes rápidos. Mas quando você precisa de algo em produção, os problemas aparecem:

- **Dados fora do seu controle**: toda conversa passa pelos servidores deles.
- **Latência imprevisível**: você não escolhe o modelo, nem onde ele roda.
- **Canais limitados**: web ou app mobile, e só.
- **Customização zero**: não dá para criar bindings, isolar agentes por canal, ou definir tool allowlists granulares.

O OpenClaw inverte essa lógica. Você mantém os dados, escolhe os modelos, define as regras de roteamento, e conecta qualquer canal de chat que seus usuários já usam.

## A arquitetura em três camadas

O OpenClaw tem três componentes principais:

### 1. Gateway (processo central)

É o cérebro da operação. Um único processo que gerencia sessões, roteamento e canais. Ele é a **fonte da verdade** — tudo passa por ele, e ele decide para onde cada mensagem vai.

```bash
# Iniciar o gateway
openclaw start --port 18889
```

### 2. Control UI (interface local)

Uma interface web que roda em `http://127.0.0.1:18789/`. Aqui você vê agentes ativos, bindings configurados, logs em tempo real. É o painel de controle da sua central telefônica.

### 3. Agentes e canais

Cada agente tem um `agentId` (o cérebro: modelo + instruções) e cada canal tem um `accountId` (a conta: um bot do Discord, um número do WhatsApp). A mágica acontece nos **bindings** — regras que conectam canais a agentes.

```json
{
  "agents": {
    "chat-rapido": {
      "model": "gpt-4o-mini",
      "skills": ["conversation"],
      "bindings": ["whatsapp:meu-numero"]
    },
    "deep-work": {
      "model": "claude-3-opus",
      "skills": ["code", "research", "analysis"],
      "bindings": ["telegram:meu-bot-deep"]
    }
  }
}
```

Neste exemplo, mensagens do WhatsApp vão para o agente "chat-rapido" (leve, rápido), enquanto mensagens do Telegram vão para "deep-work" (potente, analítico). O binding mais específico vence — se você criar uma regra para um canal específico dentro de um grupo, ela tem prioridade sobre a regra geral.

## Instalação: seu primeiro bot em 5 minutos

### Pré-requisito: Node 24

O OpenClaw é otimizado para Node 24, mas funciona com Node 22.19+ LTS. Verifique sua versão:

```bash
node --version
# Deve retornar v22.19.0 ou superior
```

Se precisar atualizar, use o gerenciador de versões `nvm`:

```bash
nvm install 24
nvm use 24
```

### Instalação

```bash
npm install -g openclaw@latest
```

Isso instala o CLI globalmente. O comando `openclaw` agora está disponível no seu terminal.

### Onboarding

```bash
openclaw onboard --install-daemon
```

Este comando faz três coisas:
1. Cria a estrutura de diretórios em `~/.openclaw/`
2. Gera o arquivo de configuração padrão `openclaw.json`
3. Instala o daemon (serviço em background) para o gateway iniciar automaticamente

### Verifique se está rodando

```bash
openclaw status
# Deve mostrar: Gateway running on port 18889
```

Acesse `http://127.0.0.1:18789/` no navegador. Você verá o Control UI com zero agentes configurados — pronto para começar.

## Exemplo funcional: seu primeiro agente

Vamos criar um agente simples que responde no terminal. Isso prova que o ecossistema funciona antes de conectarmos canais reais.

```bash
# Criar um agente de teste
openclaw agents add meu-primeiro-agente

# Verificar se foi criado
openclaw agents list

# Testar com uma mensagem direta
openclaw agents chat meu-primeiro-agente "Olá, quem é você?"
```

O agente vai responder usando o modelo padrão (gpt-4o-mini, se você tiver chave da OpenAI configurada). Se não tiver chave, ele usa o modelo local padrão.

Para configurar sua chave da OpenAI:

```bash
export OPENAI_API_KEY="sua-chave-aqui"
openclaw agents config meu-primeiro-agente --model gpt-4o-mini
```

Agora teste novamente:

```bash
openclaw agents chat meu-primeiro-agente "Explique o que é OpenClaw em uma frase"
```

Você acabou de rodar seu primeiro agente OpenClaw localmente. Sem depender de plataforma fechada. Sem enviar dados para servidores de terceiros (a não ser o modelo que você escolheu). Com controle total sobre o que acontece.

## Por que isso importa para arquitetos de IA

Se você está construindo sistemas multi-agente, o OpenClaw resolve três problemas fundamentais:

1. **Roteamento determinístico**: bindings são regras claras, não heurísticas. Você sabe exatamente qual agente atende qual canal.

2. **Isolamento por agente**: cada agente pode ter seu próprio sandbox, tool allowlist e session store. Um agente de suporte não acessa as mesmas ferramentas que um agente de moderação.

3. **Extensibilidade**: o OpenClaw é o gateway. A orquestração interna (swarms, memória vetorial, MCP) fica por conta de ferramentas como Ruflo e LangGraph, que veremos nos próximos capítulos.

## O ecossistema completo

O OpenClaw não substitui outras ferramentas — ele se integra a elas. Veja o fluxo típico que construiremos ao longo do livro:

1. **Mensagem chega** via WhatsApp, Telegram, Discord → OpenClaw Gateway
2. **Gateway roteia** para o agente correto baseado no binding
3. **Agente OpenClaw** processa a requisição ou delega para um swarm
4. **Swarm Ruflo/LangGraph** executa tarefas complexas com múltiplos agentes especializados
5. **Resultado retorna** pelo mesmo canal, com latência controlada

Isso tudo roda na sua máquina, no seu datacenter, ou em containers Docker isolados.

---

## Checklist do Arquiteto

- [ ] Node 24 (ou 22.19+ LTS) instalado e configurado
- [ ] `npm install -g openclaw@latest` executado com sucesso
- [ ] `openclaw onboard --install-daemon` concluído
- [ ] Gateway rodando: `openclaw status` mostra "running"
- [ ] Control UI acessível em `http://127.0.0.1:18789/`
- [ ] Agente de teste criado: `openclaw agents add meu-primeiro-agente`
- [ ] Chat de teste funcionando: `openclaw agents chat meu-primeiro-agente "teste"`
- [ ] Chave de API configurada (se usando modelo externo)
- [ ] Compreensão clara dos três componentes: Gateway, Control UI, Agentes/Canais
- [ ] Binding básico entendido: canal → agente via regra determinística

**Próximo passo**: No Capítulo 2, vamos conectar canais reais — WhatsApp, Telegram e Discord — e configurar bindings para que cada canal fale com o agente certo. Você terá um sistema multi-canal funcional rodando localmente.

---

# Capítulo 2. Gateway, canais e o fluxo de uma mensagem

O Gateway OpenClaw é o sistema nervoso central do seu exército de agentes. Ele não é apenas um "tradutor" entre plataformas de chat e modelos de IA — é a fonte da verdade para **sessões, roteamento e canais**. Cada mensagem que entra ou sai passa por ele, e é ele quem decide qual agente recebe o quê.

Pense no Gateway como uma central telefônica dos anos 1950, mas em esteroides digitais: operadoras (bindings) conectam chamadas (mensagens) ao ramal certo (agente), enquanto um painel de controle (Control UI) mostra todas as conexões ativas em tempo real.

## Onboarding: seu primeiro contato com o Gateway

Se você seguiu o Capítulo 1, já tem o OpenClaw instalado. Se não, o comando é único:

```bash
npm install -g openclaw@latest
```

Agora vem o passo que transforma uma instalação qualquer em um Gateway funcional:

```bash
openclaw onboard --install-daemon
```

Esse comando faz três coisas:

1. **Cria a estrutura de diretórios** em `~/.openclaw/` com o arquivo de configuração padrão `openclaw.json`
2. **Instala o daemon** (serviço em segundo plano) que mantém o Gateway rodando mesmo depois que você fecha o terminal
3. **Inicia o Gateway** na porta 18889

Para verificar se está tudo funcionando:

```bash
openclaw status
# Saída esperada: Gateway is running (PID 12345) on port 18889
```

## O Dashboard Local: seu centro de comando

Abra o navegador em `http://127.0.0.1:18789/`. Você verá o Control UI — um painel que mostra:

- **Canais ativos**: quais contas (Discord, Telegram, WhatsApp) estão conectadas
- **Agentes registrados**: quantos agentes existem e seus bindings
- **Sessões em tempo real**: quem está conversando com quem
- **Métricas básicas**: taxa de mensagens, latência, erros

O Control UI é apenas para visualização. Toda configuração é feita via CLI ou editando o `openclaw.json` diretamente.

## Adicionando Canais: a arte de conectar plataformas

Cada canal exige um ritual diferente. Vou mostrar os quatro mais comuns:

### Telegram (mais simples)

1. Fale com o [BotFather](https://t.me/botfather) no Telegram
2. Envie `/newbot` e siga as instruções
3. Guarde o token (algo como `123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11`)
4. No OpenClaw:

```bash
openclaw channels add telegram \
  --token "123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11" \
  --name "meu-bot-telegram"
```

### Discord

1. Acesse o [Discord Developer Portal](https://discord.com/developers/applications)
2. Crie uma nova aplicação e vá em "Bot"
3. Crie o token do bot e ative as intenções necessárias (Message Content Intent)
4. Convide o bot para seu servidor com escopo `bot` e permissões adequadas

```bash
openclaw channels add discord \
  --token "seu-token-discord-aqui" \
  --name "bot-discord-suporte"
```

### WhatsApp Business API

O WhatsApp é o mais burocrático. Você precisa:

1. Uma conta no [Meta for Developers](https://developers.facebook.com/)
2. Criar um app do tipo "Business"
3. Configurar o webhook (apontando para seu Gateway OpenClaw)
4. Gerar o token de acesso permanente

```bash
openclaw channels add whatsapp \
  --token "seu-token-whatsapp" \
  --phone-number "5511999999999" \
  --name "whatsapp-business"
```

### Slack

1. Acesse [api.slack.com/apps](https://api.slack.com/apps)
2. Crie um app e ative "Socket Mode" (mais simples que webhooks)
3. Adicione escopos como `chat:write`, `channels:history`
4. Instale o app no workspace

```bash
openclaw channels add slack \
  --token "xoxb-seu-token-slack" \
  --name "slack-bot-equipe"
```

## O Caminho de uma Mensagem: do usuário à resposta

Vamos rastrear uma mensagem do início ao fim. Imagine que você configurou:

- Canal Telegram conectado como `telegram:meu-bot`
- Agente `chat-rapido` com binding para esse canal
- Agente `deep-work` sem binding (não recebe mensagens)

### Passo 1: Usuário envia mensagem

Maria digita no Telegram: "Qual a previsão do tempo para amanhã?"

### Passo 2: Canal recebe e normaliza

O Gateway OpenClaw recebe a mensagem bruta do Telegram e a normaliza para um formato interno:

```json
{
  "channel": "telegram",
  "account": "meu-bot",
  "userId": "maria_123",
  "message": "Qual a previsão do tempo para amanhã?",
  "timestamp": "2025-01-15T14:30:00Z"
}
```

### Passo 3: Gateway roteia

O Gateway consulta sua tabela de bindings. A resolução é determinística: o binding mais específico vence.

```bash
# Ver bindings ativos
openclaw agents list --bindings
```

Saída esperada:

```
Agent: chat-rapido
  Bindings:
    - telegram:meu-bot (especificidade: 2)
  
Agent: deep-work
  Bindings:
    - (nenhum)
```

O binding `telegram:meu-bot` corresponde exatamente ao canal e conta. A mensagem vai para `chat-rapido`.

### Passo 4: Binding resolve para o agente

O Gateway encaminha a mensagem para o workspace do agente `chat-rapido`. Esse workspace contém:

- **Session store**: histórico da conversa com Maria
- **Tool allowlist**: quais ferramentas o agente pode usar
- **Configuração do modelo**: `gpt-4o-mini` com skills `["conversation", "quick_search"]`

### Passo 5: Agente processa

O agente `chat-rapido` recebe a mensagem, consulta o histórico, decide que precisa de uma ferramenta de busca meteorológica, executa e gera a resposta.

### Passo 6: Resposta volta

A resposta percorre o caminho inverso: agente → Gateway → canal Telegram → Maria.

```
Maria: "Qual a previsão do tempo para amanhã?"
chat-rapido: "A previsão para amanhã (16/01) em São Paulo é de 28°C com possibilidade de chuva à tarde. ☔"
```

## Depuração com Logs

Quando algo dá errado — e vai dar — os logs são seu melhor amigo:

```bash
# Ver últimas 50 linhas em tempo real
openclaw logs --tail 50
```

Exemplo de saída:

```
[2025-01-15T14:30:00Z] INFO  Gateway: Mensagem recebida de telegram:meu-bot
[2025-01-15T14:30:00Z] INFO  Router: Binding resolvido → chat-rapido (especificidade: 2)
[2025-01-15T14:30:00Z] INFO  Agent: chat-rapido processando mensagem
[2025-01-15T14:30:01Z] INFO  Agent: chat-rapido → tool call: web_search
[2025-01-15T14:30:02Z] INFO  Agent: chat-rapido → resposta gerada (150 tokens)
[2025-01-15T14:30:02Z] INFO  Gateway: Resposta enviada para telegram:meu-bot
```

Se um binding não resolver, você verá:

```
[2025-01-15T14:30:00Z] WARN  Router: Nenhum binding encontrado para telegram:meu-bot
[2025-01-15T14:30:00Z] WARN  Gateway: Mensagem não roteada → descartada
```

## Configuração Mínima de Canal no openclaw.json

Você pode editar diretamente o arquivo de configuração. Aqui está um exemplo mínimo com dois canais e dois agentes:

```json
{
  "gateway": {
    "port": 18889,
    "controlPort": 18789
  },
  "channels": {
    "telegram:meu-bot": {
      "type": "telegram",
      "token": "123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11",
      "enabled": true
    },
    "discord:bot-suporte": {
      "type": "discord",
      "token": "seu-token-discord",
      "enabled": true
    }
  },
  "agents": {
    "defaults": {
      "model": "gpt-4o-mini",
      "skills": ["conversation"]
    },
    "chat-rapido": {
      "model": "gpt-4o-mini",
      "skills": ["conversation", "quick_search"],
      "bindings": ["telegram:meu-bot"]
    },
    "deep-work": {
      "model": "claude-3-opus",
      "skills": ["code", "research", "analysis"],
      "bindings": ["discord:bot-suporte"]
    }
  }
}
```

Depois de editar, reinicie o Gateway:

```bash
openclaw restart
```

---

## Checklist do Arquiteto

- [ ] Gateway está rodando (`openclaw status`)
- [ ] Control UI acessível em `http://127.0.0.1:18789/`
- [ ] Pelo menos um canal conectado e testado (envie uma mensagem)
- [ ] Bindings configurados e visíveis (`openclaw agents list --bindings`)
- [ ] Logs monitorados por 1 minuto (`openclaw logs --tail 50`)
- [ ] Teste de roteamento: envie mensagem de cada canal e veja se chega ao agente certo
- [ ] Teste de fallback: mensagem de canal sem binding é descartada (log WARN)
- [ ] Configuração `openclaw.json` versionada (Git) e com secrets em variáveis de ambiente

No próximo capítulo, vamos transformar um agente genérico em uma máquina de tarefas específicas com skills, tools e sandboxes. Prepare o terminal.

---

# Capítulo 3. Multi-agent routing: personas, workspaces e bindings

Você tem um bot no Discord que precisa ser moderador no canal #geral, suporte técnico no #ajuda, e um contador de piadas no #off-topic. Três personalidades completamente diferentes, no mesmo servidor, rodando do mesmo gateway. Isso não é magia — é roteamento multi-agent.

Neste capítulo, vamos destrinchar o coração do OpenClaw: como bindings determinísticos conectam canais a agentes específicos, como workspaces organizam suas configurações, e por que entender agentId vs accountId é a diferença entre um sistema que funciona e um pesadelo de manutenção.

## A trindade do roteamento

Antes de qualquer código, você precisa gravar três conceitos:

**agentId** é o cérebro. Define qual modelo usar, quais instruções seguir, quais ferramentas estão disponíveis. Pense como a personalidade do agente.

**accountId** é a conta de canal. É o bot do Discord, o número do WhatsApp, o token do Telegram. É a identidade na plataforma.

**binding** é a regra que conecta os dois. Diz: "mensagens que chegam por essa conta, nesse canal específico, vão para esse agente".

A analogia: agentId é o atendente, accountId é o telefone, binding é a central telefônica que decide qual atendente atende qual ligação.

```json
{
  "agents": {
    "moderador": {
      "model": "gpt-4o-mini",
      "skills": ["moderation", "rules"],
      "bindings": ["discord:meu-servidor/geral"]
    },
    "suporte": {
      "model": "claude-3-haiku",
      "skills": ["faq", "troubleshooting"],
      "bindings": ["discord:meu-servidor/ajuda"]
    }
  }
}
```

## Bindings determinísticos: a regra de ouro

Diferente de sistemas que usam IA para decidir roteamento (caros, lentos, imprevisíveis), o OpenClaw usa bindings determinísticos. A regra é simples: **o binding mais específico vence**.

```bash
# Cenário: duas regras para o mesmo canal
openclaw agents bind moderador --channel discord --account meu-servidor --channel-id geral
openclaw agents bind suporte --channel discord --account meu-servidor --channel-id ajuda

# Mensagem em #geral → moderador
# Mensagem em #ajuda → suporte
# Mensagem em #off-topic → erro (sem binding)
```

Se você criar um binding genérico e um específico, o específico tem prioridade:

```json
{
  "agents": {
    "atendente-geral": {
      "bindings": ["discord:meu-servidor"]
    },
    "moderador": {
      "bindings": ["discord:meu-servidor/geral"]
    }
  }
}
// Mensagem em #geral → moderador (mais específico)
// Mensagem em #qualquer-outro → atendente-geral
```

Isso permite criar fallbacks elegantes: um agente genérico para canais não mapeados, e agentes especializados para canais específicos.

## Exemplo real: split de DMs no Telegram

Vamos montar um cenário prático. Você tem um número no Telegram e quer dois agentes: um para perguntas rápidas (gpt-4o-mini, barato e rápido) e outro para trabalho profundo (claude-3-opus, caro e poderoso).

```bash
# 1. Configurar as contas (assumindo que você já conectou o bot)
openclaw agents add chat-rapido
openclaw agents add deep-work

# 2. Configurar os bindings
openclaw agents bind chat-rapido --channel telegram --account meu-bot --keyword "!rapido"
openclaw agents bind deep-work --channel telegram --account meu-bot --keyword "!deep"

# 3. Verificar
openclaw agents list --bindings
```

O resultado no `openclaw.json`:

```json5
{
  agents: {
    "chat-rapido": {
      model: "gpt-4o-mini",
      skills: ["conversation", "quick_search"],
      bindings: ["telegram:meu-bot/!rapido"]
    },
    "deep-work": {
      model: "claude-3-opus",
      skills: ["code", "research", "analysis"],
      bindings: ["telegram:meu-bot/!deep"]
    }
  }
}
```

Agora, quando você manda `!rapido qual a capital do Brasil?` vai para o modelo barato. Quando manda `!deep analisa esse código e sugere refatoração` vai para o modelo caro. Você controla o custo por tipo de requisição.

## Workspaces: organizando o caos

Conforme seu sistema cresce, a configuração fica grande. Workspaces resolvem isso. Um workspace é uma pasta que contém:

- `SOUL.md`: instruções do sistema, propósito do workspace
- `AGENTS.md`: configuração dos agentes
- `openclaw.json` local: override de configurações

```
meu-projeto/
├── workspace-escrita/
│   ├── SOUL.md
│   ├── AGENTS.md
│   └── openclaw.json
├── workspace-suporte/
│   ├── SOUL.md
│   ├── AGENTS.md
│   └── openclaw.json
└── openclaw.json  (config global)
```

O `SOUL.md` define o propósito:

```markdown
# Workspace de Escrita Técnica

Este workspace gerencia agentes especializados em documentação técnica.
Todas as respostas devem seguir o guia de estilo da empresa.
Priorizar clareza sobre brevidade.
```

O `AGENTS.md` define os agentes:

```markdown
# Agentes

## writer
- Modelo: gpt-4o-mini
- Skills: writing, formatting
- Bindings: discord:servidor-docs/canal-escrita

## editor
- Modelo: claude-3-sonnet
- Skills: review, grammar
- Bindings: discord:servidor-docs/canal-revisao
```

Para ativar um workspace:

```bash
openclaw workspace use ./workspace-escrita
openclaw agents list --bindings
```

Workspaces permitem que times diferentes gerenciem seus próprios agentes sem pisar no config um do outro. O arquivo global `~/.openclaw/openclaw.json` continua sendo a fonte da verdade, mas workspaces fazem override local.

## Skills: substituição, não merge

Um ponto que pega todo mundo: **skills por agente substituem as defaults, não fazem merge**.

```json5
{
  agents: {
    defaults: {
      skills: ["conversation", "web_search", "code_interpreter"]
    },
    "meu-agente": {
      model: "gpt-4o-mini",
      skills: ["writing"]  // ← Isso substitui, não adiciona
    }
  }
}
```

`meu-agente` só tem a skill `writing`. Perdeu `conversation`, `web_search` e `code_interpreter`. Se você quer adicionar skills sem perder as defaults, precisa repetir:

```json5
"meu-agente": {
  model: "gpt-4o-mini",
  skills: ["conversation", "web_search", "writing"]  // explícito
}
```

Isso é proposital: força você a declarar intenções claras. Um agente de moderação não deveria ter `code_interpreter` por padrão.

## agent-to-agent messaging: o botão de pânico

Por padrão, agentes não conversam entre si. Se você quer que o `moderador` passe um caso complexo para o `suporte`, precisa habilitar explicitamente:

```json5
{
  agents: {
    moderador: {
      model: "gpt-4o-mini",
      skills: ["moderation"],
      bindings: ["discord:servidor/geral"],
      allowedAgentCommunication: ["suporte"]  // allowlist
    },
    suporte: {
      model: "claude-3-haiku",
      skills: ["faq", "troubleshooting"],
      bindings: ["discord:servidor/ajuda"],
      allowedAgentCommunication: ["moderador"]
    }
  }
}
```

Mantenha isso OFF até que você precise. Cada agente que pode chamar outro é um vetor de ataque potencial.

## Sandbox e tool control por agente

Cada agente pode