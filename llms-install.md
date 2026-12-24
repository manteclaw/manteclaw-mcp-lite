# Manteclaw MCP Lite — installation for AI agents (Cline)

Free MCP server with 100 read-only crypto/Base/DeFi preview tools.
No API keys, no account, no secrets required.

## Option A (recommended): remote streamable HTTP — nothing to install

Add this to your MCP settings (`cline_mcp_settings.json`):

```json
{
  "mcpServers": {
    "manteclaw-lite": {
      "url": "https://manteclaw-mcp-lite.fly.dev/mcp",
      "disabled": false,
      "autoApprove": []
    }
  }
}
```

Then reconnect/restart the MCP server in Cline and verify the tool list
loads (100 tools, e.g. `base_gas`, `token_price`, `eth_price`).

## Option B: local stdio from this repository

Requirements: Python 3.10+.

```bash
git clone https://github.com/manteclaw/manteclaw-mcp-lite.git
cd manteclaw-mcp-lite
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

MCP settings (replace `/absolute/path/to` with the clone path):

```json
{
  "mcpServers": {
    "manteclaw-lite": {
      "command": "/absolute/path/to/manteclaw-mcp-lite/.venv/bin/python",
      "args": ["/absolute/path/to/manteclaw-mcp-lite/server.py"],
      "disabled": false,
      "autoApprove": []
    }
  }
}
```

On Windows use `.venv\Scripts\python.exe` as the command instead.

## Verify

Call `base_gas` or `manteclaw_catalog`. A successful result confirms the
server is running. All tools are read-only previews backed by free public
APIs (Base RPC, DexScreener, DeFiLlama, CoinGecko, Alternative.me, ENS).
No wallet, signing, or payment is involved in this lite server.
