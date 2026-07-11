#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

echo "==> Subindo Ruflo no Docker..."
docker compose up -d --build ruflo

echo "==> Aguardando health do Ruflo..."
for i in $(seq 1 30); do
  if docker compose ps ruflo | grep -qi healthy; then
    echo "Ruflo healthy."
    break
  fi
  sleep 2
done

echo "==> Inicializando swarm Ruflo (10 agentes) dentro do container..."
docker compose exec -T ruflo sh -c '
  ruflo --version
  mkdir -p /app/workspace/swarm
  cd /app/workspace
  # init não-interativo quando disponível
  ruflo init --force 2>/dev/null || ruflo init 2>/dev/null || true
  ruflo swarm init --topology hierarchical --max-agents 10 2>/dev/null || \
    npx ruflo@latest swarm init --topology hierarchical --max-agents 10 2>/dev/null || \
    echo "(swarm init CLI best-effort — orquestração principal via LangGraph)"
  for role in queen researcher architect writer_intro writer_gateway writer_multiagent writer_swarm writer_memory writer_security editor; do
    ruflo agent spawn -t coder --name "$role" 2>/dev/null || \
      echo "spawn $role (best-effort)"
  done
  ruflo swarm status 2>/dev/null || true
'

echo "==> Gerando o livro com o swarm Python (LangGraph + DeepSeek)..."
docker compose --profile write run --rm book-swarm

echo "==> Pronto. Livro em: $ROOT/output/livro-openclaw-swarm.md"
