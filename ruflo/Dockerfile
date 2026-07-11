FROM node:22-bookworm-slim

RUN apt-get update \
  && apt-get install -y --no-install-recommends curl ca-certificates git \
  && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Ruflo (formerly Claude Flow) — agent meta-harness + MCP
RUN npm install -g ruflo@latest

RUN mkdir -p /app/workspace /app/.claude-flow /data \
  && chmod -R 777 /app /data

ENV HOME=/app
ENV NODE_ENV=production
ENV RUFLO_HOME=/app/.claude-flow

EXPOSE 3920

HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
  CMD ruflo --version || exit 1

# Keep MCP/CLI available; default command shows version + waits for swarm jobs
CMD ["sh", "-c", "echo 'Ruflo ready:' && ruflo --version && echo 'MCP: ruflo mcp start' && tail -f /dev/null"]
