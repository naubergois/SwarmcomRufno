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