# Contexto factual para o swarm (OpenClaw + multi-agent + Ruflo)

## OpenClaw
- Gateway self-hosted que conecta apps de chat (Discord, Telegram, WhatsApp, Slack, Signal, iMessage, Matrix, Teams, etc.) a agentes de IA.
- Um processo Gateway é a fonte da verdade para sessões, roteamento e canais.
- Config padrão: `~/.openclaw/openclaw.json`
- Control UI local: http://127.0.0.1:18789/
- Instalação: `npm install -g openclaw@latest` depois `openclaw onboard --install-daemon`
- Node 24 recomendado (Node 22.19+ LTS compatível)

## Multi-agent no OpenClaw
- Vários agentes no mesmo Gateway, cada um com workspace, agentDir e session store.
- Conceitos: agentId (cérebro), accountId (conta de canal), binding (roteamento inbound).
- Criar agente: `openclaw agents add <nome>`
- Listar: `openclaw agents list --bindings`
- Bindings são determinísticos; mais específico vence.
- agent-to-agent messaging é OFF por padrão e precisa allowlist explícita.
- Sandbox e tool allow/deny podem ser por agente.
- Skills: baseline em agents.defaults.skills; lista por agente substitui (não merge).

## Swarm / Ruflo
- Ruflo (ex Claude Flow) é um meta-harness de agentes: swarms, memória vetorial, MCP, plugins.
- Topologias: hierarchical, mesh, adaptive.
- CLI: `npx ruflo@latest init`, `swarm init`, `agent spawn`
- MCP: `npx ruflo@latest mcp start`
- Integração típica: OpenClaw como gateway de canais + Ruflo/LangGraph como orquestração de swarm interno.

## Padrões úteis
1. Um agente "chat" rápido no WhatsApp + um agente "deep work" no Telegram.
2. Vários bots Discord/Telegram, um por persona.
3. Grupo familiar com sandbox + tools restritas.
4. Swarm de escrita: queen/coordinator + writers especializados + editor.
5. Docker: isolar gateway OpenClaw em portas dedicadas (ex. 18889) sem misturar estado com ~/.openclaw.
