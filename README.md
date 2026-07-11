# SwarmcomRufno — OpenClaw × Swarm Book Factory

Stack:

- **Ruflo** no Docker (meta-harness / MCP / swarm CLI)
- **10 agentes** orquestrados com **LangGraph + LangChain + Pydantic**
- **DeepSeek** como LLM
- Livro completo sobre **uso do OpenClaw com Swarm**

## Agentes do swarm

| # | Role | Função |
|---|------|--------|
| 1 | `queen` | Coordenação e outline |
| 2 | `researcher` | Pesquisa factual |
| 3 | `architect` | Arquitetura OpenClaw+Swarm |
| 4 | `writer_intro` | Capítulos introdutórios / casos |
| 5 | `writer_gateway` | Gateway e canais |
| 6 | `writer_multiagent` | Bindings e multi-agent |
| 7 | `writer_swarm` | Ruflo/LangGraph e receitas |
| 8 | `writer_memory` | Memória, skills, MCP |
| 9 | `writer_security` | Segurança e sandbox |
| 10 | `editor` | Montagem do livro final |

## Pré-requisitos

- Docker Desktop rodando
- Chave DeepSeek em `.env` (`DEEPSEEK_API_KEY`)

## Subir Ruflo + gerar o livro

```bash
cp .env.example .env   # se ainda não tiver
# edite DEEPSEEK_API_KEY

chmod +x run-swarm.sh
./run-swarm.sh
```

Ou passo a passo:

```bash
# 1) Ruflo
docker compose up -d --build ruflo

# 2) Swarm de escrita (LangGraph)
docker compose --profile write run --rm book-swarm
```

Saída: `output/livro-openclaw-swarm.md`

## Rodar só o Python (sem Docker do book-swarm)

```bash
cd book_swarm
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export $(grep -v '^#' ../.env | xargs)
export OUTPUT_DIR=../output KNOWLEDGE_DIR=../knowledge PYTHONPATH=src
python -m src.main
```

## Segurança

Não commite `.env`. A chave DeepSeek ficou só no ambiente local.
Se a chave foi colada em chat, **rotacione** no painel DeepSeek.
