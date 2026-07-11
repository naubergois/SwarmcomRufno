# Notas de Pesquisa: OpenClaw + Swarm

## 1. OpenClaw Overview

- **Gateway self-hosted** para conectar apps de chat (Discord, Telegram, WhatsApp, Slack, Signal, iMessage, Matrix, Teams) a agentes de IA
- **Instalação mínima**: `npm install -g openclaw@latest && openclaw onboard --install-daemon`
- **Node 24** recomendado (Node 22.19+ LTS compatível)
- **Config padrão**: `~/.openclaw/openclaw.json`
- **Control UI local**: `http://127.0.0.1:18789/`
- **Processo Gateway** = fonte da verdade para sessões, roteamento e canais

## 2. Gateway e Canais

- Gateway único gerencia múltiplos canais simultaneamente
- Cada canal (Discord, Telegram, WhatsApp) é uma **account** conectada ao gateway
- **Roteamento inbound**: bindings determinísticos conectam canais a agentes específicos
- Regra de resolução: binding mais específico vence
- **Exemplo prático**:
  ```bash
  # Ver bindings ativos
  openclaw agents list --bindings
  
  # Logs do gateway
  openclaw logs --tail 50
  ```

## 3. Multi-Agent no OpenClaw

### Conceitos Chave
- **agentId**: cérebro do agente (modelo + instruções)
- **accountId**: conta de canal (ex: bot Discord)
- **binding**: regra de roteamento inbound (quem recebe o quê)

### Comandos CLI
```bash
# Criar novo agente
openclaw agents add meu-agente

# Listar agentes com bindings
openclaw agents list --bindings

# Configurar skills por agente
openclaw agents config meu-agente --skills "web_search,code_interpreter"
```

### Configurações por Agente
- **Sandbox**: isolamento por agente (recomendado para segurança)
- **Tool allow/deny**: lista branca/negra de ferramentas por agente
- **Skills**: baseline em `agents.defaults.skills`; lista por agente **substitui** (não faz merge)
- **agent-to-agent messaging**: OFF por padrão, precisa allowlist explícita

### Padrão de Múltiplos Agentes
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

## 4. Swarm / Ruflo / LangGraph

### Ruflo (ex Claude Flow)
- **Meta-harness** de agentes: swarms, memória vetorial, MCP, plugins
- **Topologias suportadas**: hierarchical, mesh, adaptive
- **CLI principal**:
  ```bash
  # Inicializar projeto
  npx ruflo@latest init
  
  # Iniciar swarm
  npx ruflo@latest swarm init
  
  # Spawnar agente no swarm
  npx ruflo@latest agent spawn --role writer --model claude-3-haiku
  
  # Iniciar servidor MCP
  npx ruflo@latest mcp start
  ```

### Integração OpenClaw + Ruflo
- **Padrão recomendado**: OpenClaw como gateway de canais + Ruflo/LangGraph como orquestração interna
- Fluxo típico:
  1. Mensagem chega via WhatsApp → OpenClaw
  2. OpenClaw roteia para agente específico
  3. Agente OpenClaw invoca swarm Ruflo para tarefas complexas
  4. Swarm retorna resultado → agente OpenClaw → resposta ao usuário

### Exemplo de Swarm Hierárquico
```python
# Configuração conceitual (Ruflo)
swarm = {
    "coordinator": {"model": "gpt-4o", "role": "queen"},
    "workers": [
        {"model": "claude-3-haiku", "role": "writer"},
        {"model": "gpt-4o-mini", "role": "researcher"},
        {"model": "claude-3-sonnet", "role": "editor"}
    ],
    "topology": "hierarchical",
    "memory": {"type": "vector", "store": "local"}
}
```

## 5. Memória e MCP

### Memória Vetorial
- Ruflo suporta memória vetorial nativa
- Armazenamento local ou remoto (Pinecone, Weaviate, etc.)
- Contexto persistente entre sessões do swarm

### MCP (Model Context Protocol)
- **Inicialização**: `npx ruflo@latest mcp start`
- Permite agentes acessarem ferramentas externas via protocolo padronizado
- **Casos de uso**: bancos de dados, APIs, sistemas de arquivos

### Padrão de Memória para Swarm
```yaml
# ruflo-config.yaml
memory:
  type: vector
  store: local
  path: ./memory_store
  embedding_model: text-embedding-3-small
  
mcp:
  enabled: true
  tools:
    - name: database
      endpoint: http://localhost:3001/mcp
    - name: filesystem
      endpoint: http://localhost:3002/mcp
```

## 6. Segurança

### Checklist de Segurança
- [ ] **agent-to-agent messaging**: manter OFF, habilitar apenas com allowlist
- [ ] **Sandbox por agente**: isolar agentes não confiáveis
- [ ] **Tool allow/deny**: lista explícita por agente
- [ ] **Docker isolation**: gateway OpenClaw em container separado
  ```bash
  docker run -d \
    -p 18889:18889 \
    -v $(pwd)/openclaw-config:/root/.openclaw \
    openclaw/gateway
  ```
- [ ] **Rate limiting** por canal/agente
- [ ] **Logs centralizados**: `openclaw logs --tail 100`

### Boas Práticas
- **Grupo familiar**: sandbox + tools restritas (sem execução de código)
- **Agentes públicos**: sem acesso a sistema de arquivos local
- **Rotação de chaves**: API keys em variáveis de ambiente, não no config

## 7. Receitas Práticas

### Receita 1: Chat Rápido + Deep Work
```bash
# Setup
openclaw agents add chat-rapido
openclaw agents add deep-work

# Bindings
openclaw agents bind chat-rapido --channel whatsapp --account meu-numero
openclaw agents bind deep-work --channel telegram --account bot-deep

# Configurar skills
openclaw agents config chat-rapido --skills "conversation,quick_search"
openclaw agents config deep-work --skills "code,research,analysis,writing"
```

### Receita 2: Múltiplos Bots Discord/Telegram
```json
{
  "agents": {
    "mod-bot": {
      "model": "gpt-4o-mini",
      "skills": ["moderation", "rules"],
      "bindings": ["discord:guild-123/mod-channel"]
    },
    "support-bot": {
      "model": "claude-3-haiku",
      "skills": ["faq", "troubleshooting"],
      "bindings": ["discord:guild-123/support-channel"]
    },
    "fun-bot": {
      "model": "gpt-4o-mini",
      "skills": ["games", "memes"],
      "bindings": ["discord:guild-123/general"]
    }
  }
}
```

### Receita 3: Swarm de Escrita
```yaml
# ruflo-swarm.yaml
swarm:
  name: writing-swarm
  topology: hierarchical
  coordinator:
    model: gpt-4o
    system_prompt: "You coordinate a writing team. Decompose tasks to specialists."
  agents:
    - name: researcher
      model: claude-3-haiku
      tools: [web_search, database]
    - name: writer
      model: gpt-4o-mini
      tools: [text_editor]
    - name: editor
      model: claude-3-sonnet
      tools: [grammar_check, style_guide]
  memory:
    type: vector
    store: local
```

### Receita 4: Docker Isolation
```dockerfile
# Dockerfile.openclaw
FROM node:24-alpine
RUN npm install -g openclaw@latest
COPY openclaw.json /root/.openclaw/openclaw.json
EXPOSE 18889
CMD ["openclaw", "start", "--port", "18889"]
```

```bash
# Build e run
docker build -t openclaw-gateway -f Dockerfile.openclaw .
docker run -d -p 18889:18889 --name openclaw-swarm openclaw-gateway
```

### Receita 5: Pipeline Completo (WhatsApp → Swarm)
```bash
# 1. Gateway OpenClaw
openclaw start --port 18889

# 2. Agente WhatsApp
openclaw agents add whatsapp-agent
openclaw agents bind whatsapp-agent --channel whatsapp --account business-number

# 3. Swarm Ruflo integrado
npx ruflo@latest swarm init --config swarm-config.yaml

# 4. Conectar (via MCP ou webhook)
# O agente OpenClaw chama o swarm Ruflo via API interna
```

### Checklist de Implantação
- [ ] Node 24 instalado
- [ ] `openclaw onboard --install-daemon` executado
- [ ] Config `~/.openclaw/openclaw.json` revisada
- [ ] Bindings configurados e testados
- [ ] agent-to-agent messaging configurado (se necessário)
- [ ] Sandbox e tool allow/deny por agente
- [ ] Swarm Ruflo inicializado e conectado
- [ ] Logs monitorados (`openclaw logs --tail 50`)
- [ ] Docker isolado (se aplicável)