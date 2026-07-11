# Capítulo 8. Estudos de caso e anti-padrões

Teoria sem prática é só especulação. Neste capítulo, você vai ver quatro implantações reais de sistemas multi-agente com OpenClaw e Ruflo — e, mais importante, os erros que custaram horas de debug para quem aprendeu na marra.

Cada caso inclui a configuração usada, o raciocínio por trás das decisões e as lições extraídas. Os anti-padrões vêm com exemplos concretos do que **não** fazer.

---

## Caso 1: Assistente Familiar no WhatsApp

**Cenário**: Uma família de quatro pessoas quer um assistente no grupo do WhatsApp para lembretes, conversa casual e buscar receitas. Nada de execução de código, nada de acesso a arquivos.

### Configuração

```json
{
  "agents": {
    "familia": {
      "model": "gpt-4o-mini",
      "skills": ["conversation", "quick_search"],
      "sandbox": true,
      "tools": {
        "allow": ["web_search", "reminder"],
        "deny": ["code_interpreter", "filesystem", "shell_exec"]
      },
      "agent-to-agent": false,
      "bindings": ["whatsapp:5511999999999"]
    }
  }
}
```

```bash
openclaw agents add familia
openclaw agents bind familia --channel whatsapp --account 5511999999999
openclaw agents config familia --skills "conversation,quick_search"
```

### Por que funcionou

- **Sandbox ativado**: mesmo que alguém tente injetar um prompt malicioso, o agente não consegue executar código ou acessar o sistema de arquivos.
- **Tool allow explícita**: só `web_search` e `reminder`. Nada de `code_interpreter` ou `shell_exec`.
- **agent-to-agent OFF**: o agente familiar não pode se comunicar com outros agentes do gateway, evitando vazamento de contexto entre grupos.
- **Modelo leve**: GPT-4o-mini é suficiente para conversas casuais e buscas simples; não precisa de Claude Opus para lembrar de comprar leite.

### Lição aprendida

> **Não subestime o poder de um sandbox.** Um parente curioso pode pedir "me mostre os arquivos do seu computador" — e sem sandbox, o agente tentaria obedecer.

---

## Caso 2: Coding Agent no Discord

**Cenário**: Um desenvolvedor quer um agente de IA em um canal específico do Discord para ajudar com código: revisar PRs, executar scripts Python, consultar o repositório Git. Acesso restrito ao canal `#dev-ai`.

### Configuração

```json
{
  "agents": {
    "dev-bot": {
      "model": "claude-3-sonnet",
      "skills": ["code", "debug", "git"],
      "sandbox": true,
      "tools": {
        "allow": ["code_interpreter", "git_operations", "filesystem_read"],
        "deny": ["shell_exec", "filesystem_write", "web_search"]
      },
      "agent-to-agent": false,
      "bindings": ["discord:guild-456/dev-ai"]
    }
  }
}
```

```bash
openclaw agents add dev-bot
openclaw agents bind dev-bot --channel discord --account guild-456 --channel-id dev-ai
openclaw agents config dev-bot --skills "code,debug,git"
```

### Por que funcionou

- **Canal específico**: o binding `discord:guild-456/dev-ai` garante que só mensagens daquele canal cheguem ao agente. Nada de respostas acidentais em `#general`.
- **Filesystem read-only**: o agente pode ler arquivos do repositório, mas não escrever. Segurança contra alterações não autorizadas.
- **Git operations com sandbox**: o agente executa `git diff` e `git log` em um ambiente isolado, sem acesso ao host.
- **Modelo Sonnet**: Claude 3 Sonnet é mais preciso para tarefas de código que o Haiku, sem o custo do Opus.

### Anti-padrão evitado

**Não coloque um coding agent em um canal público.** Se o `dev-bot` estivesse em `#general`, qualquer pessoa poderia pedir `execute rm -rf /` no sandbox — e embora o sandbox limite o dano, você ainda teria um agente ocupado com tarefas irrelevantes.

---

## Caso 3: Deep-Work no Telegram com Swarm

**Cenário**: Um pesquisador usa o Telegram para tarefas complexas: analisar artigos, escrever relatórios, cruzar dados de múltiplas fontes. O agente OpenClaw invoca um swarm Ruflo para tarefas que exigem coordenação entre especialistas.

### Configuração

```json
{
  "agents": {
    "deep-work": {
      "model": "claude-3-opus",
      "skills": ["research", "analysis", "writing"],
      "sandbox": true,
      "tools": {
        "allow": ["web_search", "mcp_invoke"],
        "deny": ["code_interpreter", "filesystem"]
      },
      "agent-to-agent": false,
      "bindings": ["telegram:@meu-bot-deep"]
    }
  }
}
```

```yaml
# ruflo-swarm.yaml
swarm:
  name: research-swarm
  topology: hierarchical
  coordinator:
    model: gpt-4o
    system_prompt: "Coordena pesquisa. Decompõe em busca, análise e escrita."
  agents:
    - name: researcher
      model: claude-3-haiku
      tools: [web_search, database]
    - name: analyst
      model: gpt-4o-mini
      tools: [data_processing]
    - name: writer
      model: claude-3-sonnet
      tools: [text_editor]
```

### Fluxo de execução

1. Usuário envia no Telegram: "Analise o impacto do GPT-4o na educação"
2. OpenClaw roteia para `deep-work`
3. Agente `deep-work` invoca swarm Ruflo via MCP
4. Queen decompõe: researcher busca artigos → analyst extrai dados → writer redige relatório
5. Resultado volta para `deep-work` → resposta formatada no Telegram

### Lição aprendida

> **Use `mcp_invoke` como ferramenta, não como integração direta.** O agente OpenClaw não precisa saber os detalhes do swarm; ele só chama o MCP e espera o resultado. Isso mantém o gateway limpo e a orquestração isolada no Ruflo.

---

## Caso 4: Swarm de Documentação Técnica

**Cenário**: Uma equipe de produto precisa gerar documentação técnica automaticamente: o researcher busca informações, o technical writer redige, o editor revisa, o formatting agent converte para Markdown/HTML.

### Configuração do Swarm

```yaml
# docs-swarm.yaml
swarm:
  name: docs-swarm
  topology: hierarchical
  coordinator:
    model: gpt-4o
    system_prompt: >
      Você coordena a produção de documentação técnica.
      Receba o briefing, decomponha em tarefas e distribua
      para os workers. Valide a qualidade antes de entregar.
  agents:
    - name: researcher
      model: claude-3-haiku
      tools: [web_search, database, git_log]
    - name: technical-writer
      model: claude-3-sonnet
      tools: [text_editor]
    - name: editor
      model: gpt-4o-mini
      tools: [grammar_check, style_guide]
    - name: formatting-agent
      model: claude-3-haiku
      tools: [markdown_converter, html_renderer]
  memory:
    type: vector
    store: local
    path: ./docs_memory
```

### Por que 4 agentes e não 1

- **Researcher separado**: busca informações sem poluir o contexto do writer.
- **Technical writer especializado**: usa linguagem precisa, diferente de um writer genérico.
- **Editor como gatekeeper**: pega erros que o writer não viu.
- **Formatting agent no final**: converte sem arriscar o conteúdo.

### Anti-padrão evitado

**Não coloque tudo em um agente só.** Um único Claude Opus com todas as tools faria o trabalho, mas:
- O contexto ficaria gigante (histórico de busca + rascunho + formatação)
- Erros de formatação poderiam corromper o conteúdo
- Sem paralelismo: cada etapa espera a anterior

---

## Anti-padrões: O que NÃO fazer

### 1. Misturar sessões de usuários no mesmo agente

```json
// ERRADO
{
  "agents": {
    "atendimento": {
      "bindings": ["whatsapp:numero1", "whatsapp:numero2", "telegram:bot"]
    }
  }
}
```

**Problema**: Mensagens de usuários diferentes no mesmo agente criam vazamento de contexto. João pergunta "qual meu saldo?" e Maria recebe a resposta.

**Correto**: Um agente por canal/usuário, ou use session isolation com `session_store` dedicado.

### 2. Dar tools amplas em grupos públicos

```json
// ERRADO
{
  "agents": {
    "public-bot": {
      "tools": {
        "allow": ["code_interpreter", "filesystem", "shell_exec"]
      },
      "bindings": ["discord:guild-789/general"]
    }
  }
}
```

**Problema**: Qualquer membro do servidor Discord pode executar código arbitrário. Mesmo com sandbox, você está dando poder demais para estranhos.

**Correto**: Tool allow mínima para agentes públicos. Code execution só em canais privados e com autenticação.

### 3. Rodar sem allowlist de agent-to-agent

```json
// ERRADO
{
  "agents": {
    "financeiro": { "agent-to-agent": true },
    "suporte": { "agent-to-agent": true }
  }
}
```

**Problema**: O agente `suporte` pode consultar o `financeiro` sem supervisão, potencialmente expondo dados sensíveis.

**Correto**: Mantenha `agent-to-agent: false` e crie allowlists explícitas quando necessário.

### 4. Ignorar isolamento Docker

```bash
# ERRADO
openclaw start --port 18889  # roda direto no host
```

**Problema**: Um agente com sandbox mal configurado pode acessar arquivos do host. Se o processo OpenClaw for comprometido, todo o sistema está exposto.

**Correto**:
```bash
docker run -d \
  -p 18889:18889 \
  -v $(pwd)/openclaw-config:/root/.openclaw \
  openclaw/gateway
```

### 5. Usar o mesmo modelo para tudo

```json
// ERRADO
{
  "agents": {
    "chat": { "model": "gpt-4o" },
    "code": { "model": "gpt-4o" },
    "docs": { "model": "gpt-4o" }
  }
}
```

**Problema**: GPT-4o é caro e lento para tarefas simples (conversação). Claude Haiku custa 1/10 e responde em 1/3 do tempo.

**Correto**: Use o modelo certo para cada tarefa. Mini/Haiku para conversação, Sonnet para código, Opus/GPT-4o para coordenação de swarm.

---

## Checklist do Arquiteto

- [ ] **Sandbox ativado** para todos os agentes com acesso a canais públicos
- [ ] **Tool allow/deny** configurada por agente, não global
- [ ] **agent-to-agent OFF** por padrão; só habilitar com allowlist explícita
- [ ] **Bindings específicos**: cada agente só recebe mensagens dos canais que precisa
- [ ] **Modelo adequado à tarefa**: não use o mesmo modelo para tudo
- [ ] **Docker isolation** para o gateway OpenClaw
- [ ] **Swarm com topologia hierarchical** para tarefas complexas (não um agente monolítico)
- [ ] **Memória vetorial** configurada para contexto entre sessões
- [ ] **Rate limiting** por canal e por agente
- [ ] **Logs centralizados** e monitorados (`openclaw logs --tail 50`)
- [ ] **Teste de segurança**: tente fazer o agente executar código ou acessar arquivos — ele deve falhar
- [ ] **Documentação dos bindings**: mantenha um mapa de qual canal → qual agente → quais tools