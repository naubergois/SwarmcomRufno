# Arquitetura de Referência: OpenClaw + Swarm de Escrita

## 1. Diagrama Textual da Arquitetura

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        INTERNET / REDE EXTERNA                              │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐         │
│  │ WhatsApp  │ │ Telegram │ │ Discord  │ │  Slack   │ │  Signal  │         │
│  │  (user)   │ │  (user)  │ │  (user)  │ │  (user)  │ │  (user)  │         │
│  └─────┬─────┘ └─────┬────┘ └─────┬────┘ └─────┬────┘ └─────┬────┘         │
│        │              │            │            │            │              │
├────────┼──────────────┼────────────┼────────────┼────────────┼──────────────┤
│        │              │            │            │            │              │
│  ┌─────▼──────────────▼────────────▼────────────▼────────────▼──────────┐  │
│  │                    OPENCLAW GATEWAY (porta 18889)                     │  │
│  │                                                                       │  │
│  │  ┌──────────────────────────────────────────────────────────────┐    │  │
│  │  │                    ROTEADOR DE BINDINGS                      │    │  │
│  │  │  binding: whatsapp:numero → agent:chat-rapido               │    │  │
│  │  │  binding: telegram:bot-deep → agent:deep-work               │    │  │
│  │  │  binding: discord:guild/support → agent:support-bot         │    │  │
│  │  └──────────────────────────────────────────────────────────────┘    │  │
│  │                                                                       │  │
│  │  ┌──────────────────────────────────────────────────────────────┐    │  │
│  │  │                    AGENTES OPENCLAW                          │    │  │
│  │  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │    │  │
│  │  │  │ chat-rapido  │  │  deep-work  │  │ support-bot │         │    │  │
│  │  │  │ (gpt-4o-mini)│  │(claude-opus)│  │(gpt-4o-mini)│         │    │  │
│  │  │  │ skills: conv │  │skills: code │  │skills: faq  │         │    │  │
│  │  │  │ sandbox: sim │  │ sandbox: sim│  │ sandbox: sim│         │    │  │
│  │  │  └──────┬───────┘  └──────┬──────┘  └──────┬──────┘         │    │  │
│  │  └─────────┼──────────────────┼────────────────┼────────────────┘    │  │
│  └────────────┼──────────────────┼────────────────┼─────────────────────┘  │
├───────────────┼──────────────────┼────────────────┼────────────────────────┤
│               │                  │                │                        │
│  ┌────────────▼──────────────────▼────────────────▼──────────────────┐    │
│  │                    SWARM RUFLO (Orquestrador)                     │    │
│  │                                                                   │    │
│  │  ┌────────────────────────────────────────────────────────────┐  │    │
│  │  │              COORDENADOR (Queen - gpt-4o)                  │  │    │
│  │  │  - Decompõe tarefas complexas                              │  │    │
│  │  │  - Distribui para workers especializados                   │  │    │
│  │  │  - Agrega resultados parciais                              │  │    │
│  │  └────────────────────┬───────────────────────────────────────┘  │    │
│  │                       │                                          │    │
│  │  ┌────────────────────┼──────────────────────────────────────┐  │    │
│  │  │                    │                                      │  │    │
│  │  │  ┌─────────────────▼──────────────────────────────────┐  │  │    │
│  │  │  │              WORKERS ESPECIALIZADOS                │  │  │    │
│  │  │  │                                                    │  │  │    │
│  │  │  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────┐  │  │  │    │
│  │  │  │  │researcher│ │  writer  │ │  editor  │ │fact- │  │  │  │    │
│  │  │  │  │(haiku)   │ │(mini)    │ │(sonnet)  │ │check │  │  │  │    │
│  │  │  │  └────┬─────┘ └────┬─────┘ └────┬─────┘ └──┬───┘  │  │  │    │
│  │  │  └───────┼────────────┼────────────┼───────────┼──────┘  │  │    │
│  │  └──────────┼────────────┼────────────┼───────────┼─────────┘  │    │
│  └─────────────┼────────────┼────────────┼───────────┼────────────┘    │
│                │            │            │           │                  │
├────────────────┼────────────┼────────────┼───────────┼──────────────────┤
│                │            │            │           │                  │
│  ┌─────────────▼────────────▼────────────▼───────────▼──────────────┐  │
│  │                    CAMADA DE SERVIÇOS                            │  │
│  │                                                                   │  │
│  │  ┌──────────────────┐  ┌──────────────────┐  ┌────────────────┐  │  │
│  │  │   MCP SERVER      │  │   MEMÓRIA        │  │   TOOL         │  │  │
│  │  │   (porta 3001)    │  │   VETORIAL       │  │   EXECUTOR     │  │  │
│  │  │   - Database      │  │   (local/remote) │  │   - Web Search │  │  │
│  │  │   - Filesystem    │  │   - Embeddings   │  │   - Code Exec  │  │  │
│  │  │   - APIs Externas │  │   - Histórico    │  │   - APIs       │  │  │
│  │  └──────────────────┘  └──────────────────┘  └────────────────┘  │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 2. Papéis dos 10 Agentes do Swarm de Escrita

### Coordenação (1 agente)

| Agente | Modelo | Função |
|--------|--------|--------|
| **Queen** | GPT-4o | Coordenador geral. Decompõe tarefas complexas em subtarefas, distribui para workers, agrega resultados, valida qualidade final. Mantém contexto global da sessão. |

### Pesquisa e Análise (2 agentes)

| Agente | Modelo | Função |
|--------|--------|--------|
| **Researcher** | Claude 3 Haiku | Busca informações na web, consulta bases de dados, extrai fatos relevantes. Rápido e preciso para pesquisas pontuais. |
| **Fact-Checker** | GPT-4o-mini | Verifica veracidade de afirmações, cruza fontes, identifica inconsistências. Executa após cada rascunho. |

### Produção de Conteúdo (4 agentes)

| Agente | Modelo | Função |
|--------|--------|--------|
| **Writer** | GPT-4o-mini | Redige conteúdo base seguindo briefing e pesquisa. Produz rascunhos iniciais. |
| **Technical Writer** | Claude 3 Sonnet | Especializado em documentação técnica, manuais, especificações. Usa linguagem precisa e estruturada. |
| **Creative Writer** | Claude 3 Haiku | Responsável por storytelling, copywriting, conteúdo persuasivo. Trabalha com tons variados. |
| **Translator** | GPT-4o-mini | Traduz conteúdo entre idiomas, mantendo contexto e nuances culturais. |

### Revisão e Qualidade (3 agentes)

| Agente | Modelo | Função |
|--------|--------|--------|
| **Editor** | Claude 3 Sonnet | Revisão gramatical, estilo, coesão textual. Aplica guia de estilo definido. |
| **SEO Specialist** | GPT-4o-mini | Otimiza conteúdo para mecanismos de busca: palavras-chave, meta-descrições, estrutura de headings. |
| **Formatting Agent** | Claude 3 Haiku | Converte para formato final (Markdown, HTML, PDF, DOCX). Aplica templates e formatação consistente. |

## 3. Fronteiras de Isolamento

### Nível 1: Gateway OpenClaw (Container Docker)

```
┌─────────────────────────────────────────────────────────────┐
│                    CONTAINER DOCKER                         │
│  Porta exposta: 18889 (Control UI + API)                    │
│  Volume montado: ~/.openclaw (config)                       │
│  Rede: bridge isolada                                       │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐    │
│  │  Processo Gateway (PID 1)                           │    │
│  │  - Gerencia sessões e canais                        │    │
│  │  - Sem acesso a sistema de arquivos host            │    │
│  │  - Rate limiting por canal                          │    │
│  └─────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
```

### Nível 2: Sandbox por Agente OpenClaw

```
┌─────────────────────────────────────────────────────────────┐
│                    AGENTE OPENCLAW                          │
│  agentId: deep-work                                         │
│  Sandbox: ativado                                           │
│  Tool Allow List: web_search, code_interpreter              │
│  Tool Deny List: filesystem, shell_exec                     │
│  agent-to-agent: OFF                                        │
│  Skills: code, research, analysis (substitui defaults)      │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐    │
│  │  Workspace isolado                                  │    │
│  │  - Session store dedicado                           │    │
│  │  - Histórico de conversas separado                  │    │
│  │  - Sem acesso a outros agentes                      │    │
│  └─────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
```

### Nível 3: Workers do Swarm (Ruflo)

```
┌─────────────────────────────────────────────────────────────┐
│                    SWARM RUFLO                               │
│  Topologia: hierarchical                                    │
│  Memória: vetorial local (./memory_store)                   │
│                                                             │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐  │
│  │  Worker 1    │    │  Worker 2    │    │  Worker 3    │  │
│  │  (researcher)│    │  (writer)    │    │  (editor)    │  │
│  │              │    │              │    │              │  │
│  │  Tools:      │    │  Tools:      │    │  Tools:      │  │
│  │  - web_search│    │  - text_edit │    │  - grammar   │  │
│  │  - database  │    │  - format    │    │  - style_guide│  │
│  │              │    │              │    │              │  │
│  │  Memória:    │    │  Memória:    │    │  Memória:    │  │
│  │  compart.    │    │  compart.    │    │  compart.    │  │
│  └──────────────┘    └──────────────┘    └──────────────┘  │
│                                                             │
│  Comunicação: apenas via coordenador (queen)                │
│  Sem comunicação direta entre workers                       │
└─────────────────────────────────────────────────────────────┘
```

### Nível 4: Serviços Externos (MCP)

```
┌─────────────────────────────────────────────────────────────┐
│                    MCP SERVER (porta 3001)                  │
│  Autenticação: API key                                     │
│  Rate limit: 100 req/min                                   │
│  Logs: todos os acessos registrados                        │
│                                                             │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐  │
│  │  Database    │    │  Filesystem  │    │  APIs        │  │
│  │  (read-only) │    │  (sandbox)   │    │  (allowlist) │  │
│  │              │    │              │    │              │  │
│  │  Acesso:     │    │  Acesso:     │    │  Acesso:     │  │
│  │  apenas queen│    │  apenas queen│    │  workers     │  │
│  └──────────────┘    └──────────────┘    └──────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

## 4. Pontos de Integração

### 4.1 OpenClaw → Ruflo (Gateway para Swarm)

```
┌─────────────────────────────────────────────────────────────────┐
│              INTEGRAÇÃO VIA API INTERNA                         │
│                                                                 │
│  OpenClaw Agent                                                 │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Quando recebe tarefa complexa:                         │    │
│  │  1. Serializa contexto da conversa                     │    │
│  │  2. Chama endpoint Ruflo: POST /swarm/execute          │    │
│  │  3. Aguarda resposta (sync ou async com webhook)       │    │
│  │  4. Formata resposta para o canal original             │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                 │
│  Ruflo Swarm                                                     │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Endpoint: /swarm/execute                               │    │
│  │  Payload: { task, context, memory_id }                  │    │
│  │  Resposta: { result, tokens_used, agents_involved }     │    │
│  └─────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────┘
```

### 4.2 Ruflo → MCP (Swarm para Ferramentas)

```
┌─────────────────────────────────────────────────────────────────┐
│              INTEGRAÇÃO VIA PROTOCOLO MCP                       │
│                                                                 │
│  Worker (ex: researcher)                                        │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Precisa buscar dados:                                  │    │
│  │  1. Envia requisição MCP formatada                     │    │
│  │  2. MCP Server roteia para ferramenta correta          │    │
│  │  3. Retorna resultado padronizado                      │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                 │
│  MCP Server                                                     │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Rotas:                                                 │    │
│  │  /mcp/database → query SQL (read-only)                 │    │
│  │  /mcp/filesystem → read/write (sandbox)                │    │
│  │  /mcp/web → search/fetch (com rate limit)              │    │
│  │  /mcp/code → execute (sandbox, timeout 30s)            │    │
│  └─────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────┘
```

### 4.3 Memória Compartilhada (Contexto entre Sessões)

```
┌─────────────────────────────────────────────────────────────────┐
│              MEMÓRIA VETORIAL (Ruflo Nativo)                    │
│                                                                 │
│  Fluxo de Armazenamento:                                        │
│  1. Queen decide salvar contexto relevante                     │
│  2. Gera embedding via text-embedding-3-small                  │
│  3. Armazena em memória local (./memory_store)                 │
│  4. Workers consultam memória quando necessário                │
│                                                                 │
│  Estrutura do Documento:                                        │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  {                                                        │    │
│  │    "id": "mem_001",                                       │    │
│  │    "session_id": "whatsapp_123",                          │    │
│  │    "agent": "deep-work",                                  │    │
│  │    "content": "Resumo da conversa...",                    │    │
│  │    "embedding": [0.123, -0.456, ...],                     │    │
│  │    "metadata": {                                          │    │
│  │      "timestamp": "2024-01-15T10:30:00Z",                 │    │
│  │      "type": "conversation_summary",                      │    │
│  │      "tokens": 500                                        │    │
│  │    }                                                      │    │
│  │  }                                                        │    │
│  └─────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────┘
```

### 4.4 Webhook de Retorno (Async para Tarefas Longas)

```
┌─────────────────────────────────────────────────────────────────┐
│              INTEGRAÇÃO ASSÍNCRONA                              │
│                                                                 │
│  Para tarefas que demoram > 30s:                                │
│                                                                 │
│  OpenClaw → Ruflo: POST /swarm/execute_async                   │
│  Resposta imediata: { task_id: "swarm_001", status: "queued" } │
│                                                                 │
│  Ruflo → OpenClaw (quando pronto):                             │
│  POST /webhook/swarm-complete                                  │
│  Payload: { task_id, result, metrics }                         │
│                                                                 │
│  OpenClaw então envia resposta ao usuário no canal original    │
└─────────────────────────────────────────────────────────────────┘
```

## 5. Checklist de Implantação

### Pré-requisitos
- [ ] Node 24 instalado
- [ ] Docker instalado (para isolamento)
- [ ] Portas 18889 (OpenClaw) e 3001 (MCP) liberadas

### OpenClaw Gateway
- [ ] `npm install -g openclaw@latest`
- [ ] `openclaw onboard --install-daemon`
- [ ] Configurar `~/.openclaw/openclaw.json`
- [ ] Testar Control UI: http://127.0.0.1:18789/

### Agentes OpenClaw
- [ ] `openclaw agents add chat-rapido`
- [ ] `openclaw agents add deep-work`
- [ ] Configurar sandbox por agente
- [ ] Configurar tool allow/deny lists
- [ ] Configurar bindings (canais → agentes)

### Swarm Ruflo
- [ ] `npx ruflo@latest init`
- [ ] `npx ruflo@latest swarm init --config swarm-config.yaml`
- [ ] Configurar topologia hierarchical
- [ ] Definir 10 agentes com papéis e modelos
- [ ] Configurar memória vetorial local

### MCP Server
- [ ] `npx ruflo@latest mcp start`
- [ ] Configurar ferramentas: database, filesystem, web, code
- [ ] Definir allowlists e rate limits
- [ ] Testar conexão dos workers

### Integração Final
- [ ] Conectar OpenClaw → Ruflo via API
- [ ] Configurar webhook de retorno
- [ ] Testar fluxo completo: WhatsApp → Agente → Swarm → Resposta
- [ ] Monitorar logs: `openclaw logs --tail 50`

### Segurança
- [ ] agent-to-agent messaging OFF
- [ ] Sandbox ativado para todos agentes
- [ ] Tool allow/deny lists configuradas
- [ ] Docker isolation implementado
- [ ] Rate limiting por canal/agente
- [ ] API keys em variáveis de ambiente
- [ ] Logs centralizados e monitorados