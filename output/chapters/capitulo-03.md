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

Cada agente pode ter seu próprio nível de isolamento:

```json5
{
  agents: {
    "agente-confiado": {
      model: "gpt-4o",
      sandbox: false,
      tools: {
        allow: ["web_search", "code_interpreter", "filesystem"],
        deny: []
      }
    },
    "agente-publico": {
      model: "gpt-4o-mini",
      sandbox: true,
      tools: {
        allow: ["web_search"],
        deny: ["code_interpreter", "filesystem", "shell_exec"]
      }
    }
  }
}
```

O `agente-publico` não executa código, não acessa arquivos. Se alguém pedir "rode um script Python", o agente vai responder "não posso fazer isso". O `agente-confiado` tem acesso total.

## Comandos essenciais

```bash
# Listar todos os agentes com bindings
openclaw agents list --bindings

# Criar binding
openclaw agents bind <agent-id> --channel <canal> --account <conta>

# Remover binding
openclaw agents unbind <agent-id> --channel <canal> --account <conta>

# Ver configuração completa de um agente
openclaw agents config <agent-id>

# Trocar de workspace
openclaw workspace use <caminho>

# Ver logs do gateway (útil para debug de roteamento)
openclaw logs --tail 50 | grep "routing"
```

## Debug de roteamento

Quando uma mensagem não chega no agente certo, o problema geralmente é:

1. **Binding não existe**: a mensagem cai em um buraco negro. Verifique com `openclaw agents list --bindings`.
2. **Binding genérico demais**: outro binding mais específico está roubando a mensagem.
3. **Conta não conectada**: o bot Discord/Telegram não está online.
4. **agent-to-agent OFF**: um agente tentou passar a mensagem para outro e falhou silenciosamente.

O log do gateway mostra o caminho completo:

```
[2024-01-15 10:30:00] INFO: Incoming message from discord:servidor/geral
[2024-01-15 10:30:00] DEBUG: Resolving binding... found: moderador (specificity: 3)
[2024-01-15 10:30:00] INFO: Routing to agent: moderador (gpt-4o-mini)
```

## Checklist do Arquiteto

- [ ] Mapeei todos os canais que cada agente precisa atender
- [ ] Configurei bindings específicos (canal/nome) antes de genéricos
- [ ] Testei que o binding mais específico realmente vence
- [ ] Verifiquei que skills por agente substituem defaults (não fazem merge)
- [ ] Habilitei agent-to-agent messaging apenas com allowlist explícita
- [ ] Configurei sandbox e tool allow/deny por agente
- [ ] Organizei workspaces para times ou projetos diferentes
- [ ] Testei roteamento com `openclaw logs --tail 50 | grep routing`
- [ ] Documentei em AGENTS.md o propósito de cada agente e seus bindings
- [ ] Criei um agente fallback para canais não mapeados (binding genérico)