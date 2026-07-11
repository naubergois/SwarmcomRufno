# Capítulo 5. Memória, sessões, skills e MCP

Se você chegou até aqui, já tem um gateway OpenClaw rodando com múltiplos agentes e canais. Mas um agente sem memória é como um atendente que esquece seu nome a cada frase. Pior: sem um sistema claro de sessões, skills e ferramentas externas, seus agentes vão se pisar, perder contexto e responder com informações desatualizadas.

Neste capítulo, vamos organizar a casa. Você vai entender como OpenClaw gerencia sessões por agente, como o Memory Wiki (QMD) mantém conhecimento persistente, como skills funcionam na prática e, finalmente, como o MCP (Model Context Protocol) expõe ferramentas externas de forma padronizada. No final, seu swarm terá memória de longo prazo sem virar uma bagunça.

## Sessões: cada agente tem seu próprio histórico

No OpenClaw, **sessões são por agente**. Isso não é um detalhe técnico — é uma decisão arquitetural. Cada agente tem seu próprio `session store`, seu próprio histórico de conversas e seu próprio workspace. Um agente de suporte no Discord não vê as conversas do agente de moderação no Telegram, a menos que você explicitamente permita.

```bash
# Verifique as sessões ativas de cada agente
openclaw sessions list --agent chat-rapido
openclaw sessions list --agent deep-work
```

O comando acima mostra quantas sessões ativas cada agente mantém. Por padrão, o OpenClaw mantém as últimas 50 mensagens por sessão — configurável em `agents.defaults.max_session_messages`.

```json
{
  "agents": {
    "defaults": {
      "max_session_messages": 50,
      "session_ttl_minutes": 60
    },
    "chat-rapido": {
      "model": "gpt-4o-mini",
      "max_session_messages": 20  // substitui o default
    }
  }
}
```

**Por que isolar sessões?** Imagine que você tem um agente para suporte ao cliente e outro para vendas. O agente de vendas não precisa saber que o cliente reclamou três vezes do mesmo problema — e se souber, pode soar insincero. Isolamento de sessão é controle de contexto.

## Memory Wiki: conhecimento que não morre com a sessão

Sessões são voláteis. Quando expiram ou são limpas, o histórico vai embora. Para conhecimento que precisa persistir — FAQs internas, manuais de produto, políticas da empresa — você usa o **Memory Wiki**.

O Memory Wiki no OpenClaw funciona por **vaults** (repositórios de conhecimento). Cada vault é um diretório com arquivos Markdown (QMD — Quick Markdown Documents). O agente consulta esses documentos como fonte de verdade antes de responder.

```bash
# Estrutura de vaults
~/.openclaw/memory/
├── vault-produto/
│   ├── faq.md
│   ├── precos.md
│   └── politicas.md
└── vault-tecnico/
    ├── api-docs.md
    └── troubleshooting.md
```

Para conectar um vault a um agente:

```json
{
  "agents": {
    "support-bot": {
      "model": "gpt-4o-mini",
      "memory_vaults": ["vault-produto", "vault-tecnico"]
    }
  }
}
```

**Formato QMD** é Markdown puro com um cabeçalho opcional de metadados:

```markdown
---
title: FAQ do Produto
version: 2.1
last_reviewed: 2024-06-15
---

## Como resetar a senha?

1. Acesse a página de login
2. Clique em "Esqueci minha senha"
3. Siga o link enviado por email

## Quais formas de pagamento?

Cartão de crédito, boleto bancário e Pix.
```

O agente consulta esses documentos automaticamente quando o prompt do usuário toca nos temas cobertos. Você não precisa programar nada — o OpenClaw faz a busca semântica no vault.

## Skills: baseline vs. substituição

Skills são capacidades que você dá aos agentes — como "conversation", "code", "research", "web_search". O OpenClaw tem um conjunto de skills padrão definido em `agents.defaults.skills`. Mas aqui vem a pegadinha: **a lista de skills por agente substitui completamente a baseline**, não faz merge.

```json
{
  "agents": {
    "defaults": {
      "skills": ["conversation", "web_search", "basic_math"]
    },
    "chat-rapido": {
      "model": "gpt-4o-mini",
      "skills": ["conversation", "quick_search"]
      // chat-rapido NÃO tem "basic_math" — substituiu!
    },
    "deep-work": {
      "model": "claude-3-opus",
      "skills": ["code", "research", "analysis", "writing"]
      // deep-work não tem "conversation" — proposital
    }
  }
}
```

**Regra prática**: se você quer que um agente tenha TODAS as skills padrão MAIS algumas extras, copie a lista inteira. Não existe herança parcial. Isso é irritante no começo, mas evita surpresas — você sabe exatamente o que cada agente pode fazer.

```bash
# Ver skills ativas de um agente
openclaw agents config deep-work --show-skills

# Atualizar skills (substitui completamente)
openclaw agents config chat-rapido --skills "conversation,quick_search,basic_math"
```

## MCP: a ponte para o mundo real

Se skills são as mãos do agente, o **MCP (Model Context Protocol)** é o sistema nervoso que conecta essas mãos a ferramentas externas. MCP é um protocolo padronizado que permite agentes acessarem bancos de dados, sistemas de arquivos, APIs externas — tudo com uma interface consistente.

O Ruflo tem suporte nativo a MCP. Para iniciar o servidor:

```bash
npx ruflo@latest mcp start
```

Isso levanta um servidor MCP na porta 3001 (padrão). Os workers do seu swarm podem então usar ferramentas expostas via MCP sem saber detalhes de implementação — elas só precisam do endpoint.

```yaml
# ruflo-config.yaml
mcp:
  enabled: true
  servers:
    - name: database
      endpoint: http://localhost:3001/mcp
      tools:
        - query
        - schema
    - name: filesystem
      endpoint: http://localhost:3002/mcp
      tools:
        - read
        - write
        - list
```

**Casos de uso comuns**:

| Ferramenta MCP | O que expõe | Exemplo de uso |
|---|---|---|
| Database | Consultas SQL (read-only) | Researcher busca dados de vendas |
| Filesystem | Leitura/escrita em diretório sandbox | Writer salva rascunho |
| Web Search | Busca e scraping controlado | Fact-checker verifica fontes |
| Code Executor | Sandbox para execução segura | Technical Writer testa snippet |

## Memória vetorial no swarm: compartilhar sem misturar

No swarm Ruflo, a memória vetorial resolve um dilema clássico: como permitir que workers compartilhem contexto sem compartilhar identidade. O researcher busca informações, o writer usa o mesmo contexto para redigir, o editor verifica — tudo sem que um worker "veja" a conversa privada do outro.

```yaml
# ruflo-config.yaml
memory:
  type: vector
  store: local
  path: ./memory_store
  embedding_model: text-embedding-3-small
```

O fluxo funciona assim:

1. **Queen** (coordenador) recebe uma tarefa complexa
2. Queen salva o briefing na memória vetorial com um `session_id`
3. Researcher consulta a memória, busca informações, salva resultados com o mesmo `session_id`
4. Writer consulta a memória, vê o briefing + resultados da pesquisa, redige
5. Editor consulta a memória, vê tudo, revisa

```python
# Conceitual: como a memória vetorial conecta workers
session_id = "task_whatsapp_20240115"

# Researcher salva
memory.store(
    session_id=session_id,
    content="Preços dos concorrentes: R$ 49,90 (média)",
    metadata={"agent": "researcher", "type": "market_data"}
)

# Writer recupera
context = memory.query(
    session_id=session_id,
    query="preços concorrência"
)
# Retorna o que o researcher salvou
```

**Dica importante**: use `text-embedding-3-small` da OpenAI como modelo de embedding. É barato, rápido e preciso o suficiente para 99% dos casos. Se você quer rodar localmente, alternativas como `all-MiniLM-L6-v2` funcionam, mas a qualidade da busca semântica cai um pouco.

## Exemplo prático: pipeline completo de memória

Vamos juntar tudo. Um usuário envia pelo WhatsApp: "Quero um artigo sobre IA em saúde, comparando os 3 principais players."

```bash
# 1. Gateway OpenClaw recebe a mensagem
# 2. Roteia para o agente deep-work (binding: whatsapp:numero)
# 3. Agente deep-work invoca swarm Ruflo

# No swarm:
# Queen recebe a tarefa, salva na memória vetorial
# Researcher busca dados de mercado (via MCP → database)
# Researcher salva resultados na memória
# Writer consulta memória, redige artigo
# Editor revisa, salva versão final
# Queen retorna resultado para agente OpenClaw
# Agente OpenClaw responde no WhatsApp
```

O usuário vê apenas a resposta final. Por trás, três workers colaboraram usando a mesma memória vetorial, sem jamais se comunicarem diretamente.

## Checklist do Arquiteto

- [ ] Configurei `max_session_messages` por agente (ou usei o default)
- [ ] Criei vaults QMD no diretório `~/.openclaw/memory/`
- [ ] Conectei vaults aos agentes que precisam deles
- [ ] Verifiquei skills por agente — lembrei que substituem, não fazem merge
- [ ] Iniciei servidor MCP: `npx ruflo@latest mcp start`
- [ ] Configurei ferramentas MCP no `ruflo-config.yaml`
- [ ] Defini `embedding_model: text-embedding-3-small` na memória vetorial
- [ ] Testei fluxo completo: sessão → memória wiki → skills → MCP → resposta
- [ ] Verifiquei logs: `openclaw logs --tail 50` para garantir que não há vazamento de sessão entre agentes

Memória bem configurada é o que separa um chatbot de um assistente que realmente entende o contexto. No próximo capítulo, vamos explorar como orquestrar esses agentes em topologias mais complexas — incluindo o padrão "orquestrador e workers" que você já viu aqui, mas com muito mais poder.