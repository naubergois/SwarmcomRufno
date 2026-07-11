# Capítulo 7. Receitas práticas: do zero ao swarm de produção

Teoria sem execução é só especulação. Neste capítulo, você vai construir um sistema multi-agente completo — do `npm install` ao primeiro teste com mensagem real. Vamos usar OpenClaw como gateway de canais, três agentes com funções distintas, e um swarm Ruflo hierárquico para processamento pesado.

O resultado final: uma mensagem no WhatsApp dispara uma orquestração com 4 modelos de IA diferentes, e a resposta volta formatada no mesmo chat. Tudo self-hosted, sem depender de plataforma fechada.

## 7.1 Instalação e configuração do gateway

Comece instalando o OpenClaw. O Node 24 é recomendado, mas o 22.19+ LTS também funciona.

```bash
# Verificar versão do Node
node --version  # precisa ser >= 22.19

# Instalar OpenClaw globalmente
npm install -g openclaw@latest

# Inicializar daemon e criar config padrão
openclaw onboard --install-daemon
```

O comando `onboard` cria o arquivo `~/.openclaw/openclaw.json` com a configuração inicial. Verifique se o gateway está rodando:

```bash
# Iniciar gateway manualmente (caso o daemon não tenha subido)
openclaw start --port 18889

# Verificar status
openclaw status

# Acessar Control UI
echo "Abra http://127.0.0.1:18789/ no navegador"
```

**O que aconteceu aqui**: o OpenClaw iniciou um processo gateway na porta 18889, que é a fonte da verdade para sessões, canais e roteamento. A Control UI na 18789 permite gerenciar tudo visualmente.

## 7.2 Criando três agentes com personalidades diferentes

Vamos criar três agentes, cada um com um propósito e canal específico:

```bash
# 1. Agente de chat rápido (WhatsApp - respostas rápidas)
openclaw agents add chat-rapido
openclaw agents config chat-rapido \
  --model gpt-4o-mini \
  --skills "conversation,quick_search" \
  --sandbox true

# 2. Agente de trabalho profundo (Telegram - tarefas complexas)
openclaw agents add deep-work
openclaw agents config deep-work \
  --model claude-3-opus \
  --skills "code,research,analysis,writing" \
  --sandbox true

# 3. Agente de suporte (Discord - FAQ e troubleshooting)
openclaw agents add support-bot
openclaw agents config support-bot \
  --model gpt-4o-mini \
  --skills "faq,troubleshooting" \
  --sandbox true
```

Repare que a lista de `skills` de cada agente **substitui** completamente as skills padrão definidas em `agents.defaults.skills`. Não há merge — ou você usa o padrão, ou define uma lista explícita.

## 7.3 Configurando bindings: quem recebe o quê

Bindings são as regras de roteamento que conectam canais a agentes. O OpenClaw usa resolução determinística: o binding mais específico vence.

```bash
# Binding do WhatsApp para o chat-rapido
openclaw agents bind chat-rapido \
  --channel whatsapp \
  --account "seu-numero-aqui"

# Binding do Telegram para o deep-work
openclaw agents bind deep-work \
  --channel telegram \
  --account "seu-bot-deep"

# Binding do Discord para o support-bot
openclaw agents bind support-bot \
  --channel discord \
  --account "guild-123/support-channel"
```

Verifique se os bindings estão ativos:

```bash
openclaw agents list --bindings
```

A saída deve mostrar cada agente com seu respectivo canal e conta. Se algo estiver errado, revise as credenciais de cada canal (tokens de bot, números verificados, etc.).

## 7.4 Inicializando o swarm Ruflo

Agora vamos criar o swarm hierárquico que será invocado pelo agente `deep-work` quando receber tarefas complexas.

```bash
# Inicializar projeto Ruflo
npx ruflo@latest init

# Inicializar swarm
npx ruflo@latest swarm init --config swarm-config.yaml
```

Crie o arquivo `swarm-config.yaml` com a topologia hierarchical e 4 agentes especializados:

```yaml
# swarm-config.yaml
swarm:
  name: writing-swarm
  topology: hierarchical
  coordinator:
    model: gpt-4o
    system_prompt: >
      Você coordena uma equipe de escrita. Receba a tarefa do usuário,
      decomponha em subtarefas, distribua para os workers especializados,
      e agregue os resultados finais. Mantenha o contexto global da sessão.
  agents:
    - name: researcher
      model: claude-3-haiku
      tools: [web_search, database]
      system_prompt: "Busque informações precisas e relevantes para a tarefa."
    - name: writer
      model: gpt-4o-mini
      tools: [text_editor]
      system_prompt: "Produza rascunhos claros e bem estruturados."
    - name: editor
      model: claude-3-sonnet
      tools: [grammar_check, style_guide]
      system_prompt: "Revise gramática, estilo e coesão textual."
  memory:
    type: vector
    store: local
    path: ./memory_store
    embedding_model: text-embedding-3-small
```

Inicie o servidor MCP para as ferramentas:

```bash
npx ruflo@latest mcp start
```

Teste se o swarm está operacional:

```bash
npx ruflo@latest swarm status
```

## 7.5 Conectando OpenClaw ao Ruflo

A integração acontece via API interna. O agente `deep-work` do OpenClaw chama o endpoint `/swarm/execute` do Ruflo quando recebe uma tarefa complexa.

Crie um script de integração no diretório do agente:

```javascript
// deep-work-integration.js
// Este script é chamado pelo OpenClaw quando o agente deep-work
// precisa delegar tarefas complexas ao swarm Ruflo

const SWARM_URL = 'http://localhost:3000/swarm/execute';

async function invokeSwarm(task, context) {
  const response = await fetch(SWARM_URL, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      task: task,
      context: context,
      memory_id: context.session_id
    })
  });
  
  if (!response.ok) {
    throw new Error(`Swarm error: ${response.status}`);
  }
  
  return response.json();
}

// Exportar para o OpenClaw usar
module.exports = { invokeSwarm };
```

Configure o agente `deep-work` para usar este script. No `openclaw.json`, adicione:

```json
{
  "agents": {
    "deep-work": {
      "model": "claude-3-opus",
      "skills": ["code", "research", "analysis", "writing"],
      "bindings": ["telegram:seu-bot-deep"],
      "integration": {
        "script": "./deep-work-integration.js",
        "trigger": "complex_task"
      }
    }
  }
}
```

Para tarefas que demoram mais de 30 segundos, configure o modo assíncrono com webhook:

```javascript
// No deep-work-integration.js
async function invokeSwarmAsync(task, context) {
  const response = await fetch('http://localhost:3000/swarm/execute_async', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      task: task,
      context: context,
      webhook_url: 'http://localhost:18889/webhook/swarm-complete'
    })
  });
  
  const { task_id } = await response.json();
  return { task_id, status: 'queued' };
}
```

## 7.6 Testando o fluxo completo

Hora de validar tudo. Envie uma mensagem pelo WhatsApp para o número configurado no binding `chat-rapido`.

**Fluxo esperado**:

1. Mensagem chega no gateway OpenClaw (porta 18889)
2. Binding resolve: `whatsapp:seu-numero` → agente `chat-rapido`
3. Agente `chat-rapido` processa com GPT-4o-mini e skills de conversação
4. Se a tarefa for simples (ex: "qual o horário de funcionamento?"), responde direto
5. Se for complexa (ex: "escreva um artigo técnico sobre Kubernetes"), delega para `deep-work`
6. `deep-work` invoca o swarm Ruflo via POST `/swarm/execute`
7. Queen (GPT-4o) decompõe a tarefa, distribui para researcher/writer/editor
8. Resultado agregado volta para o agente OpenClaw
9. Resposta formatada enviada de volta ao WhatsApp

Para monitorar em tempo real:

```bash
# Logs do gateway
openclaw logs --tail 50

# Logs específicos de um agente
openclaw logs --agent deep-work --tail 20

# Ver sessões ativas
openclaw sessions list
```

Se algo falhar, verifique:

```bash
# Testar conectividade com o swarm
curl -X POST http://localhost:3000/swarm/status

# Verificar bindings
openclaw agents list --bindings

# Reiniciar gateway sem perder estado
openclaw restart
```

## 7.7 Isolamento com Docker

Para ambientes de produção, isole o gateway em um container Docker:

```dockerfile
# Dockerfile.openclaw
FROM node:24-alpine

RUN npm install -g openclaw@latest

# Copiar configuração
COPY openclaw.json /root/.openclaw/openclaw.json

# Porta do gateway
EXPOSE 18889

# Health check
HEALTHCHECK --interval=30s --timeout=10s --retries=3 \
  CMD curl -f http://localhost:18889/health || exit 1

CMD ["openclaw", "start", "--port", "18889"]
```

Construa e execute:

```bash
docker build -t openclaw-gateway -f Dockerfile.openclaw .

docker run -d \
  --name openclaw-swarm \
  -p 18889:18889 \
  -v $(pwd)/openclaw-config:/root/.openclaw \
  --restart unless-stopped \
  openclaw-gateway
```

Para o swarm Ruflo, outro container:

```dockerfile
# Dockerfile.ruflo
FROM node:24-alpine

RUN npx ruflo@latest init

COPY swarm-config.yaml /app/swarm-config.yaml

EXPOSE 3000

CMD ["npx", "ruflo@latest", "swarm", "start", "--config", "swarm-config.yaml"]
```

```bash
docker build -t ruflo-swarm -f Dockerfile.ruflo .

docker run -d \
  --name ruflo-swarm \
  -p 3000:3000 \
  -v $(pwd)/memory_store:/app/memory_store \
  --restart unless-stopped \
  ruflo-swarm
```

## 7.8 Operação contínua

Com tudo rodando, aqui estão os comandos essenciais do dia a dia:

```bash
# Monitoramento
openclaw logs --tail 50
openclaw status
openclaw sessions list

# Health check
curl http://localhost:18889/health
curl http://localhost:3000/swarm/health

# Restart seguro (drena conexões antes de reiniciar)
openclaw restart --graceful 30

# Backup da configuração
cp ~/.openclaw/openclaw.json ~/.openclaw/openclaw.json.bak

# Rotação de logs (se estiver usando systemd)
journalctl --rotate --vacuum-size=100M
```

## Checklist do Arquiteto

- [ ] Node 24 instalado e `openclaw@latest` rodando
- [ ] Gateway acessível em `http://127.0.0.1:18789/` (Control UI)
- [ ] 3 agentes criados: `chat-rapido`, `deep-work`, `support-bot`
- [ ] Skills configuradas por agente (substituindo defaults)
- [ ] Bindings testados: cada canal roteia para o agente correto
- [ ] Swarm Ruflo inicializado com topologia hierarchical
- [ ] 4 workers definidos: queen, researcher, writer, editor
- [ ] Memória vetorial configurada em `./memory_store`
- [ ] Servidor MCP rodando e acessível
- [ ] Script de integração OpenClaw → Ruflo implementado
- [ ] Webhook de retorno configurado para tarefas assíncronas
- [ ] Fluxo completo testado: WhatsApp → agente → swarm → resposta
- [ ] Dockerfile criado para isolamento do gateway
- [ ] Container rodando com `--restart unless-stopped`
- [ ] Health checks configurados
- [ ] Logs monitorados: `openclaw logs --tail 50`
- [ ] Backup da configuração realizado
- [ ] agent-to-agent messaging permanece OFF
- [ ] Sandbox ativado para todos os agentes