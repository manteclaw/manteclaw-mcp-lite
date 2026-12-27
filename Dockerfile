# Manteclaw MCP Lite — streamable HTTP on Fly.io, stdio when CMD is overridden
# (e.g. `docker run --rm -i <image> python server.py` for local MCP clients /
# Glama introspection). Base is minor-pinned; pin by digest at release time
# from a machine with Docker (`docker buildx imagetools inspect
# python:3.12-slim`) — do not hand-write a digest.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PORT=8080

LABEL org.opencontainers.image.title="Manteclaw MCP Lite" \
      org.opencontainers.image.version="1.1.6" \
      org.opencontainers.image.licenses="Apache-2.0" \
      org.opencontainers.image.source="https://github.com/manteclaw/manteclaw-mcp-lite" \
      io.modelcontextprotocol.server.name="io.github.manteclaw/manteclaw-mcp-lite"

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt \
    && groupadd --system app \
    && useradd --system --gid app --home-dir /app app \
    && mkdir -p /data \
    && chown -R app:app /app /data

COPY --chown=app:app server.py ./

# Non-root. NOTE (Fly): the mcp_lite_data volume mounts over /data and may
# contain root-owned markers.jsonl from earlier root runs — chown the volume
# contents to app:app before deploying this image, or task-marker writes
# will fail (normal tools are unaffected).
USER app

EXPOSE 8080

# Matches fly.toml's /health check. Only meaningful in the default --http
# mode; a stdio CMD override serves no HTTP port.
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD ["python", "-c", "import os, urllib.request; urllib.request.urlopen('http://127.0.0.1:' + os.environ.get('PORT', '8080') + '/health', timeout=4)"]

CMD ["python", "server.py", "--http"]
