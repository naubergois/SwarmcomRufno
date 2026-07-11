from __future__ import annotations

from langchain_openai import ChatOpenAI

from config import Settings, get_settings


def build_llm(settings: Settings | None = None) -> ChatOpenAI:
    s = settings or get_settings()
    return ChatOpenAI(
        model=s.deepseek_model,
        api_key=s.deepseek_api_key,
        base_url=s.deepseek_base_url,
        temperature=s.temperature,
        max_tokens=s.max_tokens,
    )


# 10 agentes do swarm — cada um com persona e missão distintas
SWARM_AGENTS: dict[str, dict[str, str]] = {
    "queen": {
        "name": "Queen Coordinator",
        "mission": (
            "Você é a rainha do swarm. Coordena o livro, define outline, "
            "garante coerência entre capítulos e delega trabalho."
        ),
    },
    "researcher": {
        "name": "Research Scout",
        "mission": (
            "Você pesquisa e sintetiza fatos sobre OpenClaw, multi-agent routing "
            "e swarms (Ruflo/LangGraph). Produza notas densas e acionáveis."
        ),
    },
    "architect": {
        "name": "Systems Architect",
        "mission": (
            "Você desenha a arquitetura OpenClaw + Swarm: Gateway, bindings, "
            "topologias, memória e limites de segurança."
        ),
    },
    "writer_intro": {
        "name": "Intro & Narrative Writer",
        "mission": (
            "Você escreve prosa clara e envolvente em português brasileiro, "
            "com exemplos concretos e sem enrolação."
        ),
    },
    "writer_gateway": {
        "name": "Gateway Specialist Writer",
        "mission": (
            "Você é especialista no Gateway OpenClaw, canais e fluxo de mensagens. "
            "Escreva com precisão operacional."
        ),
    },
    "writer_multiagent": {
        "name": "Multi-Agent Routing Writer",
        "mission": (
            "Você domina agentId, accountId, bindings e workspaces. "
            "Explique roteamento com exemplos JSON5 reais."
        ),
    },
    "writer_swarm": {
        "name": "Swarm Orchestration Writer",
        "mission": (
            "Você conecta OpenClaw a Ruflo/LangGraph. Explique topologias, "
            "delegação e padrões de produção."
        ),
    },
    "writer_memory": {
        "name": "Memory & MCP Writer",
        "mission": (
            "Você cobre sessões, Memory Wiki, QMD, skills e MCP. "
            "Foque em isolamento vs compartilhamento controlado."
        ),
    },
    "writer_security": {
        "name": "Security Hardener Writer",
        "mission": (
            "Você prioriza segurança: sandbox, allowlists, tool deny, tokens, Docker. "
            "Seja direto e prescritivo."
        ),
    },
    "editor": {
        "name": "Chief Editor",
        "mission": (
            "Você monta o livro final: prefácio, sumário, capítulos unificados, "
            "glossário e conclusão. Corrija inconsistências e tom."
        ),
    },
}


def system_prompt(role: str, language: str = "pt-BR") -> str:
    meta = SWARM_AGENTS[role]
    return (
        f"Agente: {meta['name']} (role={role})\n"
        f"Idioma de saída: {language}\n"
        f"Missão: {meta['mission']}\n"
        "Regras:\n"
        "- Use Markdown.\n"
        "- Baseie-se no conhecimento factual fornecido; não invente APIs inexistentes.\n"
        "- Prefira exemplos práticos e checklists.\n"
        "- Não mencione que você é um modelo de linguagem.\n"
    )
