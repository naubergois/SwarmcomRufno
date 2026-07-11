from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from agents import SWARM_AGENTS
from config import get_settings
from graph import run_swarm


def _write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"[ok] wrote {path} ({len(content)} chars)")


def main() -> int:
    settings = get_settings()
    out = Path(settings.output_dir)
    out.mkdir(parents=True, exist_ok=True)

    print("=" * 60)
    print("OpenClaw × Swarm — Book Generation Swarm")
    print(f"Model: {settings.deepseek_model} @ {settings.deepseek_base_url}")
    print(f"Agents: {len(SWARM_AGENTS)}")
    for role, meta in SWARM_AGENTS.items():
        print(f"  - {role}: {meta['name']}")
    print("=" * 60)

    result = run_swarm(topic="Uso do OpenClaw com Swarm")

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    book_path = out / "livro-openclaw-swarm.md"
    meta_path = out / f"swarm-run-{stamp}.json"
    research_path = out / "research-notes.md"
    arch_path = out / "architecture-notes.md"
    chapters_dir = out / "chapters"

    _write(book_path, result.assembled_book or "# (livro vazio)")
    _write(research_path, result.research_notes or "")
    _write(arch_path, result.architecture_notes or "")

    for chapter in result.chapters:
        _write(
            chapters_dir / f"capitulo-{chapter.number:02d}.md",
            chapter.content_md,
        )

    meta = {
        "status": result.status,
        "topic": result.topic,
        "language": result.language,
        "errors": result.errors,
        "agents": list(SWARM_AGENTS.keys()),
        "outline": result.outline.model_dump() if result.outline else None,
        "chapter_word_counts": {
            str(c.number): c.word_count for c in result.chapters
        },
        "book_path": str(book_path),
        "generated_at": stamp,
    }
    _write(meta_path, json.dumps(meta, ensure_ascii=False, indent=2))

    print("=" * 60)
    print(f"STATUS: {result.status}")
    print(f"BOOK:   {book_path}")
    print(f"META:   {meta_path}")
    if result.errors:
        print(f"WARN:   {result.errors}")
    print("=" * 60)
    return 0 if result.status == "done" and result.assembled_book else 1


if __name__ == "__main__":
    sys.exit(main())
