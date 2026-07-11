# Capítulo 6. Segurança, sandbox e isolamento

Sistemas multi-agente são como um prédio comercial: cada agente é um inquilino diferente. Você não daria a chave do cofre do banco para a loja de conveniência no térreo, certo? Pois é exatamente isso que acontece quando agentes compartilham o mesmo workspace sem isolamento.

Um gateway OpenClaw exposto sem proteção é uma porta destrancada. Um agente com acesso total a ferramentas é um funcionário com a chave do cofre. Neste capítulo, você vai construir as paredes, as fechaduras e os alarmes do seu sistema.

## Princípio do menor privilégio

A regra de ouro: **nada é permitido até que seja explicitamente autorizado**. Isso se aplica a três dimensões:

1. **Comunicação entre agentes**: OFF por padrão
2. **Ferramentas disponíveis**: lista vazia por padrão
3. **Acesso a canais**: binding explícito por agente

```bash
# Verificar estado atual das permissões
openclaw agents list --bindings --verbose

# Exemplo de saída esperada
# agentId: chat-rapido
#   agent-to-agent: OFF
#   tools: [conversation]
#   bindings: [whatsapp:numero]
#   sandbox: ativo
```

## agent-to-agent messaging: a porta dos fundos

Por padrão, agentes OpenClaw não conversam entre si. Isso evita que um agente comprometido alastre o problema para outros. Se precisar dessa comunicação, crie uma allowlist explícita:

```json
{
  "agents": {
    "chat-rapido": {
      "agent-to-agent": {
        "enabled": true,
        "allowlist": ["deep-work"],
        "max_messages_per_session": 10
      }
    },
    "deep-work": {
      "agent-to-agent": {
        "enabled": false
      }
    }
  }
}
```

**Regra prática**: só habilite comunicação bidirecional se ambos os agentes estiverem no mesmo nível de confiança. Um agente público de FAQ não deve conversar com um agente que tem acesso a banco de dados.

## Sandbox por agente

Cada agente deve ter seu próprio workspace isolado. Pense nisso como apartamentos separados no mesmo prédio: cada um tem sua porta, suas chaves e seu espaço privado.

```json
{
  "agents": {
    "chat-rapido": {
      "sandbox": {
        "enabled": true,
        "workspace": "/tmp/sandboxes/chat-rapido",
        "max_storage_mb": 100,
        "session_ttl_minutes": 60
      }
    },
    "deep-work": {
      "sandbox": {
        "enabled": true,
        "workspace": "/tmp/sandboxes/deep-work",
        "max_storage_mb": 500,
        "session_ttl_minutes": 1440
      }
    }
  }
}
```

O sandbox isola:
- **Workspace**: diretório temporário exclusivo
- **Sessão**: histórico de conversas separado
- **Memória**: vetores e embeddings não compartilhados

```bash
# Verificar sandboxes ativos
ls -la /tmp/sandboxes/
# chat-rapido  deep-work

# Inspecionar workspace de um agente
openclaw agents inspect chat-rapido --sandbox
```

## Tool allow/deny lists

Nem todo agente precisa de todas as ferramentas. Um agente de atendimento ao cliente não deve executar código Python. Um agente de pesquisa não precisa de acesso ao sistema de arquivos.

```json
{
  "agents": {
    "familia": {
      "model": "gpt-4o-mini",
      "skills": ["conversation", "quick_search"],
      "tools": {
        "allow": ["web_search", "weather"],
        "deny": ["code_interpreter", "filesystem", "shell_exec"]
      }
    },
    "coding-agent": {
      "model": "claude-3-opus",
      "skills": ["code", "debug"],
      "tools": {
        "allow": ["code_interpreter", "filesystem_read"],
        "deny": ["shell_exec", "network_access"]
      }
    }
  }
}
```

**Importante**: a lista de skills por agente **substitui** a baseline em `agents.defaults.skills`. Não faz merge. Se você quer que o agente herde as skills padrão mais algumas específicas, inclua todas explicitamente.

```bash
# Configurar skills via CLI
openclaw agents config coding-agent \
  --skills "code,debug,conversation" \
  --allow-tools "code_interpreter,filesystem_read" \
  --deny-tools "shell_exec,network_access"
```

## Mention gating: só quem é chamado responde

Em canais com múltiplos agentes (ex: Discord com vários bots), o mention gating garante que apenas o agente mencionado responda. Isso evita que vários agentes respondam simultaneamente à mesma mensagem.

```json
{
  "agents": {
    "mod-bot": {
      "mention_gating": {
        "enabled": true,
        "mode": "strict"
      }
    },
    "support-bot": {
      "mention_gating": {
        "enabled": true,
        "mode": "relaxed"
      }
    }
  }
}
```

Modos:
- **strict**: só responde se for mencionado explicitamente
- **relaxed**: responde se mencionado ou se for o único agente no canal

## Tokens de gateway: protegendo o endpoint

O Control UI em `http://127.0.0.1:18789/` não deve ficar exposto publicamente. Use tokens de autenticação:

```bash
# Gerar token de acesso
openclaw config set gateway.token $(openssl rand -hex 32)

# Configurar no arquivo
openclaw config set gateway.auth_required true

# Verificar configuração
openclaw config get gateway
# {
#   "token": "a1b2c3...",
#   "auth_required": true,
#   "port": 18789
# }
```

Para acesso remoto, use um proxy reverso com autenticação:

```nginx
# nginx.conf
server {
    listen 443 ssl;
    server_name gateway.seusistema.com;

    location / {
        proxy_pass http://127.0.0.1:18789;
        auth_basic "Gateway Access";
        auth_basic_user_file /etc/nginx/.htpasswd;
    }
}
```

## Docker isolation: o container como fortaleza

Isole o gateway OpenClaw em um container Docker. Isso impede que um agente comprometido acesse o sistema host.

```dockerfile
# Dockerfile.openclaw
FROM node:24-alpine

RUN npm install -g openclaw@latest

COPY openclaw.json /root/.openclaw/openclaw.json

EXPOSE 18889

CMD ["openclaw", "start", "--port", "18889"]
```

```bash
# Build e run com segurança
docker build -t openclaw-gateway -f Dockerfile.openclaw .

docker run -d \
  --name openclaw-swarm \
  --restart unless-stopped \
  -p 18889:18889 \
  -v $(pwd)/openclaw-config:/root/.openclaw:ro \
  -e OPENAI_API_KEY=${OPENAI_API_KEY} \
  -e ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY} \
  --memory="2g" \
  --cpus="2" \
  --security-opt=no-new-privileges:true \
  openclaw-gateway
```

Pontos importantes:
- **Volume read-only**: montagem `:ro` para config
- **API keys em env vars**: nunca no config
- **Limites de recursos**: `--memory` e `--cpus`
- **Sem privilégios extras**: `--security-opt=no-new-privileges`

## Boas práticas de operação

### Rotação de chaves

```bash
# Boa prática: variáveis de ambiente
export OPENAI_API_KEY="sk-..."
export ANTHROPIC_API_KEY="sk-ant-..."

# Ruim prática: chave no config
# "api_key": "sk-..."  # NUNCA FAÇA ISSO

# Rotação automática (exemplo com cron)
0 0 * * 1 /usr/local/bin/rotate-keys.sh
```

### Rate limiting por canal/agente

```json
{
  "gateway": {
    "rate_limiting": {
      "global": {
        "requests_per_minute": 100,
        "burst": 20
      },
      "per_channel": {
        "whatsapp:numero": {
          "requests_per_minute": 30
        },
        "telegram:bot-deep": {
          "requests_per_minute": 50
        }
      },
      "per_agent": {
        "chat-rapido": {
          "requests_per_minute": 20
        },
        "deep-work": {
          "requests_per_minute": 60
        }
      }
    }
  }
}
```

### Logs centralizados

```bash
# Monitorar em tempo real
openclaw logs --tail 100 --level warn

# Filtrar por agente
openclaw logs --agent deep-work --tail 50

# Exportar para análise
openclaw logs --since 24h --format json > logs_$(date +%Y%m%d).json

# Verificar tentativas de acesso negado
openclaw logs --level error --grep "access denied"
```

### Alertas de segurança

Configure notificações para eventos críticos:

```bash
# Exemplo: webhook para Slack quando algo suspeito acontecer
openclaw config set alerts.webhook "https://hooks.slack.com/services/..."

# Eventos monitorados
# - tool_denied: agente tentou usar ferramenta bloqueada
# - auth_failure: tentativa de acesso inválida
# - rate_limit_exceeded: abuso de rate limit
# - sandbox_escape: tentativa de sair do sandbox
```

## Checklist de Segurança do Arquiteto

- [ ] **agent-to-agent messaging**: OFF para todos os agentes
- [ ] Se habilitado, allowlist explícita com limites de mensagens
- [ ] **Sandbox ativado** para cada agente com workspace isolado
- [ ] **Tool allow/deny lists** configuradas por agente
- [ ] Agentes familiares sem `code_interpreter` ou `shell_exec`
- [ ] Agentes de coding com sandbox restrito
- [ ] **Mention gating** ativado em canais multi-agente
- [ ] **Token de gateway** gerado e autenticação obrigatória
- [ ] Control UI acessível apenas via localhost ou proxy com auth
- [ ] **Docker isolation**: gateway em container separado
- [ ] Volume de config montado como read-only (`:ro`)
- [ ] API keys em variáveis de ambiente, nunca no config
- [ ] **Rate limiting** configurado por canal e por agente
- [ ] **Logs centralizados** com monitoramento de eventos críticos
- [ ] Alertas configurados para `tool_denied`, `auth_failure`, `sandbox_escape`
- [ ] Rotação periódica de chaves de API
- [ ] Teste de penetração básico: tentar acessar ferramentas negadas
- [ ] Teste de isolamento: verificar que agentes não compartilham sessão