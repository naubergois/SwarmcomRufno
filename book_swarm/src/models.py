from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


AgentRole = Literal[
    "queen",
    "researcher",
    "architect",
    "writer_intro",
    "writer_gateway",
    "writer_multiagent",
    "writer_swarm",
    "writer_memory",
    "writer_security",
    "editor",
]


class ChapterSpec(BaseModel):
    number: int
    title: str
    agent: AgentRole
    brief: str
    target_words: int = 1200


class BookOutline(BaseModel):
    title: str
    subtitle: str
    audience: str
    chapters: list[ChapterSpec]
    style_notes: list[str] = Field(default_factory=list)


class ChapterDraft(BaseModel):
    number: int
    title: str
    agent: AgentRole
    content_md: str
    word_count: int = 0


class BookState(BaseModel):
    """Estado compartilhado do swarm LangGraph."""

    topic: str = "Uso do OpenClaw com Swarm"
    language: str = "pt-BR"
    knowledge: str = ""
    outline: BookOutline | None = None
    research_notes: str = ""
    architecture_notes: str = ""
    chapters: list[ChapterDraft] = Field(default_factory=list)
    assembled_book: str = ""
    status: str = "boot"
    errors: list[str] = Field(default_factory=list)


DEFAULT_CHAPTERS: list[ChapterSpec] = [
    ChapterSpec(
        number=1,
        title="O que é o OpenClaw e por que importa",
        agent="writer_intro",
        brief=(
            "Apresente o OpenClaw como gateway self-hosted multi-canal, "
            "público-alvo, diferenças vs assistentes hospedados, e visão geral "
            "do ecossistema (Gateway, Control UI, nodes, canais)."
        ),
    ),
    ChapterSpec(
        number=2,
        title="Gateway, canais e o fluxo de uma mensagem",
        agent="writer_gateway",
        brief=(
            "Explique o Gateway como fonte da verdade, onboarding, dashboard, "
            "canais (Telegram/Discord/WhatsApp/Slack), e o caminho mensagem → agente → resposta."
        ),
    ),
    ChapterSpec(
        number=3,
        title="Multi-agent routing: personas, workspaces e bindings",
        agent="writer_multiagent",
        brief=(
            "Cubra agentId, accountId, bindings, workspaces, SOUL.md/AGENTS.md, "
            "roteamento determinístico, exemplos Discord/Telegram/WhatsApp e DM split."
        ),
        target_words=1500,
    ),
    ChapterSpec(
        number=4,
        title="Swarm: Ruflo, LangGraph e coordenação de times de agentes",
        agent="writer_swarm",
        brief=(
            "Compare OpenClaw multi-agent com swarms (Ruflo/LangGraph): topologias "
            "hierarchical/mesh/adaptive, queen/coordinator, delegação de capítulos/tarefas, "
            "quando usar cada abordagem e como combiná-las."
        ),
        target_words=1500,
    ),
    ChapterSpec(
        number=5,
        title="Memória, sessões, skills e MCP",
        agent="writer_memory",
        brief=(
            "Sessões por agente, Memory Wiki por vault, QMD, skills shared vs per-agent, "
            "MCP tools, e como um swarm compartilha contexto sem misturar personas."
        ),
    ),
    ChapterSpec(
        number=6,
        title="Segurança, sandbox e isolamento",
        agent="writer_security",
        brief=(
            "Allowlists, mention gating, sandbox por agente, tool allow/deny, "
            "agent-to-agent off por padrão, tokens de gateway, e boas práticas em Docker."
        ),
    ),
    ChapterSpec(
        number=7,
        title="Receitas práticas: do zero ao swarm de produção",
        agent="writer_swarm",
        brief=(
            "Passo a passo: instalar OpenClaw, criar 3+ agentes, bindings, "
            "ligar Ruflo/LangGraph para orquestração interna, exemplo de swarm de escrita "
            "e checklist de operação (logs, restart, health)."
        ),
        target_words=1400,
    ),
    ChapterSpec(
        number=8,
        title="Estudos de caso e anti-padrões",
        agent="writer_intro",
        brief=(
            "Casos: assistente familiar sandboxed, coding agent no Discord, deep-work no Telegram, "
            "swarm de documentação. Anti-padrões: misturar sessões, tools amplas em grupos, "
            "sem allowlist, sem isolamento Docker."
        ),
    ),
]
