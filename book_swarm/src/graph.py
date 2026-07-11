from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Annotated, TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import END, StateGraph
from pydantic import ValidationError
from tenacity import retry, stop_after_attempt, wait_exponential

from agents import SWARM_AGENTS, build_llm, system_prompt
from config import get_settings
from models import (
    DEFAULT_CHAPTERS,
    BookOutline,
    BookState,
    ChapterDraft,
    ChapterSpec,
)


class GraphState(TypedDict, total=False):
    topic: str
    language: str
    knowledge: str
    outline_json: str
    research_notes: str
    architecture_notes: str
    chapters_json: str
    assembled_book: str
    status: str
    errors: Annotated[list[str], lambda a, b: (a or []) + (b or [])]


def _out_dir() -> Path:
    return Path(get_settings().output_dir)


def _save_partial(name: str, content: str) -> None:
    path = _out_dir() / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    preview = content[:400].replace("\n", " ")
    print(f"[partial] {path.name} ({len(content)} chars) :: {preview}...", flush=True)
    sys.stdout.flush()


def _word_count(text: str) -> int:
    return len([w for w in text.split() if w.strip()])


@retry(stop=stop_after_attempt(4), wait=wait_exponential(multiplier=2, min=2, max=30))
def _invoke(role: str, user_content: str, language: str) -> str:
    print(f"[agent:{role}] invocando DeepSeek...", flush=True)
    llm = build_llm()
    messages = [
        SystemMessage(content=system_prompt(role, language)),
        HumanMessage(content=user_content),
    ]
    result = llm.invoke(messages)
    text = str(result.content)
    print(f"[agent:{role}] ok — {len(text)} chars / ~{_word_count(text)} palavras", flush=True)
    return text


def load_knowledge(knowledge_dir: str) -> str:
    root = Path(knowledge_dir)
    parts: list[str] = []
    if root.exists():
        for path in sorted(root.glob("**/*.md")):
            parts.append(f"# Fonte: {path.name}\n{path.read_text(encoding='utf-8')}")
    return "\n\n".join(parts) if parts else "(sem knowledge files)"


def node_boot(state: GraphState) -> GraphState:
    settings = get_settings()
    knowledge = load_knowledge(settings.knowledge_dir)
    return {
        "topic": state.get("topic") or "Uso do OpenClaw com Swarm",
        "language": settings.book_language,
        "knowledge": knowledge,
        "chapters_json": "[]",
        "errors": [],
        "status": "research",
    }


def node_research(state: GraphState) -> GraphState:
    prompt = (
        f"Tópico do livro: {state['topic']}\n\n"
        f"Conhecimento factual:\n{state['knowledge']}\n\n"
        "Produza notas de pesquisa estruturadas (bullets) cobrindo:\n"
        "1) OpenClaw overview\n2) Gateway/canais\n3) Multi-agent\n"
        "4) Swarm/Ruflo/LangGraph\n5) Memória/MCP\n6) Segurança\n"
        "7) Receitas práticas\nInclua comandos CLI reais quando possível."
    )
    notes = _invoke("researcher", prompt, state["language"])
    _save_partial("01-research-notes.md", notes)
    return {"research_notes": notes, "status": "architect"}


def node_architect(state: GraphState) -> GraphState:
    prompt = (
        f"Tópico: {state['topic']}\n\n"
        f"Notas de pesquisa:\n{state['research_notes']}\n\n"
        f"Conhecimento:\n{state['knowledge']}\n\n"
        "Desenhe a arquitetura de referência OpenClaw + Swarm em Markdown:\n"
        "- Diagrama textual (boxes/arrows)\n"
        "- Papéis dos 10 agentes deste swarm de escrita\n"
        "- Fronteiras de isolamento\n"
        "- Pontos de integração Ruflo/LangGraph/MCP"
    )
    notes = _invoke("architect", prompt, state["language"])
    _save_partial("02-architecture-notes.md", notes)
    return {"architecture_notes": notes, "status": "outline"}


def node_outline(state: GraphState) -> GraphState:
    chapters = DEFAULT_CHAPTERS
    prompt = (
        f"Tópico: {state['topic']}\n"
        f"Notas de pesquisa:\n{state['research_notes']}\n"
        f"Arquitetura:\n{state['architecture_notes']}\n\n"
        "Como Queen, refine o outline do livro. Responda APENAS JSON válido com schema:\n"
        "{\n"
        '  "title": str,\n'
        '  "subtitle": str,\n'
        '  "audience": str,\n'
        '  "style_notes": [str],\n'
        '  "chapters": [{"number": int, "title": str, "agent": str, "brief": str, "target_words": int}]\n'
        "}\n"
        f"Use estes capítulos base (pode ajustar títulos/briefs, mantenha 8 capítulos e agents válidos):\n"
        f"{json.dumps([c.model_dump() for c in chapters], ensure_ascii=False)}\n"
        f"Agents válidos: {list(SWARM_AGENTS)}"
    )
    raw = _invoke("queen", prompt, state["language"])
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        if cleaned.startswith("json"):
            cleaned = cleaned[4:].strip()
    try:
        outline = BookOutline.model_validate_json(cleaned)
    except (ValidationError, json.JSONDecodeError):
        outline = BookOutline(
            title="OpenClaw com Swarm",
            subtitle="Do Gateway multi-canal à orquestração de times de agentes",
            audience="Desenvolvedores e power users que operam agentes self-hosted",
            chapters=DEFAULT_CHAPTERS,
            style_notes=[
                "Português brasileiro claro",
                "Exemplos práticos e JSON5",
                "Tom técnico acessível",
            ],
        )
        _save_partial("03-outline.json", outline.model_dump_json(indent=2))
        return {
            "outline_json": outline.model_dump_json(),
            "status": "write",
            "errors": ["outline_fallback_used"],
        }
    _save_partial("03-outline.json", outline.model_dump_json(indent=2))
    return {"outline_json": outline.model_dump_json(), "status": "write"}


def node_write_chapters(state: GraphState) -> GraphState:
    outline = BookOutline.model_validate_json(state["outline_json"])
    drafts: list[ChapterDraft] = []
    chapters_dir = _out_dir() / "chapters"
    chapters_dir.mkdir(parents=True, exist_ok=True)
    for chapter in outline.chapters:
        role = chapter.agent if chapter.agent in SWARM_AGENTS else "writer_intro"
        print(
            f"[write] capítulo {chapter.number}/{len(outline.chapters)} "
            f"via {role}: {chapter.title}",
            flush=True,
        )
        prompt = (
            f"Livro: {outline.title} — {outline.subtitle}\n"
            f"Público: {outline.audience}\n"
            f"Estilo: {', '.join(outline.style_notes)}\n\n"
            f"Notas de pesquisa:\n{state['research_notes']}\n\n"
            f"Arquitetura:\n{state['architecture_notes']}\n\n"
            f"Conhecimento factual:\n{state['knowledge']}\n\n"
            f"Escreva o CAPÍTULO {chapter.number}: {chapter.title}\n"
            f"Brief: {chapter.brief}\n"
            f"Meta aproximada: {chapter.target_words} palavras.\n"
            "Estrutura sugerida: introdução curta, seções com ##, exemplos, "
            "checklist final do capítulo. Não inclua título do livro no topo; "
            f"comece com '# Capítulo {chapter.number}. {chapter.title}'."
        )
        content = _invoke(role, prompt, state["language"])
        draft = ChapterDraft(
            number=chapter.number,
            title=chapter.title,
            agent=role,  # type: ignore[arg-type]
            content_md=content,
            word_count=_word_count(content),
        )
        drafts.append(draft)
        _save_partial(f"chapters/capitulo-{chapter.number:02d}.md", content)
    return {
        "chapters_json": json.dumps([d.model_dump() for d in drafts], ensure_ascii=False),
        "status": "edit",
    }


def node_edit(state: GraphState) -> GraphState:
    outline = BookOutline.model_validate_json(state["outline_json"])
    chapters = [ChapterDraft.model_validate(c) for c in json.loads(state["chapters_json"])]
    joined = "\n\n---\n\n".join(c.content_md for c in sorted(chapters, key=lambda x: x.number))
    agent_table = "\n".join(
        f"| {role} | {meta['name']} | {meta['mission'][:80]}... |"
        for role, meta in SWARM_AGENTS.items()
    )
    prompt = (
        f"Monte o LIVRO COMPLETO em Markdown.\n\n"
        f"Título: {outline.title}\nSubtítulo: {outline.subtitle}\n"
        f"Público: {outline.audience}\n\n"
        "Inclua nesta ordem:\n"
        "1) Capa (título, subtítulo, nota de autoria do swarm)\n"
        "2) Prefácio da Queen explicando o método (10 agentes)\n"
        "3) Sumário\n"
        "4) Capítulos (já escritos — unifique tom, corrija inconsistências leves)\n"
        "5) Apêndice A: glossário OpenClaw/Swarm\n"
        "6) Apêndice B: tabela dos 10 agentes deste swarm\n"
        "7) Conclusão e próximos passos\n\n"
        f"Tabela de agentes (use no apêndice):\n"
        f"| Role | Nome | Missão |\n|---|---|---|\n{agent_table}\n\n"
        f"Arquitetura de referência:\n{state['architecture_notes']}\n\n"
        f"CAPÍTULOS:\n{joined}\n"
    )
    book = _invoke("editor", prompt, state["language"])
    _save_partial("livro-openclaw-swarm.md", book)
    return {"assembled_book": book, "status": "done"}


def build_graph():
    g = StateGraph(GraphState)
    g.add_node("boot", node_boot)
    g.add_node("research", node_research)
    g.add_node("architect", node_architect)
    g.add_node("outline", node_outline)
    g.add_node("write_chapters", node_write_chapters)
    g.add_node("edit", node_edit)

    g.set_entry_point("boot")
    g.add_edge("boot", "research")
    g.add_edge("research", "architect")
    g.add_edge("architect", "outline")
    g.add_edge("outline", "write_chapters")
    g.add_edge("write_chapters", "edit")
    g.add_edge("edit", END)
    return g.compile()


def run_swarm(topic: str | None = None) -> BookState:
    app = build_graph()
    initial: GraphState = {
        "topic": topic or "Uso do OpenClaw com Swarm",
        "status": "boot",
        "errors": [],
        "chapters_json": "[]",
    }
    final = app.invoke(initial)
    outline = None
    if final.get("outline_json"):
        outline = BookOutline.model_validate_json(final["outline_json"])
    chapters = []
    if final.get("chapters_json"):
        chapters = [ChapterDraft.model_validate(c) for c in json.loads(final["chapters_json"])]
    return BookState(
        topic=final.get("topic", ""),
        language=final.get("language", "pt-BR"),
        knowledge=final.get("knowledge", ""),
        outline=outline,
        research_notes=final.get("research_notes", ""),
        architecture_notes=final.get("architecture_notes", ""),
        chapters=chapters,
        assembled_book=final.get("assembled_book", ""),
        status=final.get("status", "unknown"),
        errors=final.get("errors", []),
    )
