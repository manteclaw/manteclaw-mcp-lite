#!/usr/bin/env python3
"""Run the published utility test vectors (TEST_VECTORS.json).

Usage:
  .venv/bin/python test_vectors.py            # live endpoint
  .venv/bin/python test_vectors.py --local    # spawn server.py --http locally
  .venv/bin/python test_vectors.py <url>      # any streamable-HTTP MCP endpoint

Each vector: exact tools/call input, expected isError flag, and exact /
contains / regex assertions on the text body with the trailing catalog
funnel line stripped. "$LATEST+10000" inputs are resolved from
base_block_time at call time. Exit code 0 iff every vector passes.
"""

import asyncio
import json
import os
import re
import subprocess
import sys
import time

for _var in ("NO_PROXY", "no_proxy"):
    _val = os.environ.get(_var)
    if _val:
        os.environ[_var] = ",".join(
            p.strip() for p in _val.split(",") if p.strip() and "[" not in p and "]" not in p
        )

import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

HERE = os.path.dirname(os.path.abspath(__file__))
LIVE_URL = "https://manteclaw-mcp-lite.fly.dev/mcp"
LOCAL_PORT = os.environ.get("TEST_PORT", "18177")


def _text(result) -> str:
    body = "\n".join(
        getattr(b, "text", "") for b in result.content if getattr(b, "text", None)
    )
    lines = [ln for ln in body.splitlines() if not ln.startswith("More: full holder breakdowns")]
    return "\n".join(lines).strip()


def _check(vector: dict, is_error: bool, body: str) -> list:
    problems = []
    expect = vector["expect"]
    if is_error != expect["is_error"]:
        problems.append(f"isError={is_error}, expected {expect['is_error']}")
    if "exact" in expect and body != expect["exact"]:
        problems.append(f"exact mismatch:\n--- got ---\n{body}\n--- expected ---\n{expect['exact']}")
    for needle in expect.get("contains", []):
        if needle not in body:
            problems.append(f"missing substring: {needle!r}")
    for pattern in expect.get("regex", []):
        if not re.search(pattern, body, re.MULTILINE):
            problems.append(f"regex not matched: {pattern!r}")
    return problems


async def run(url: str) -> int:
    with open(os.path.join(HERE, "TEST_VECTORS.json"), encoding="utf-8") as fh:
        pack = json.load(fh)
    vectors = pack["vectors"]
    passed = failed = 0
    async with streamablehttp_client(url) as (read, write, _):
        async with ClientSession(read, write) as session:
            init = await session.initialize()
            tools = await session.list_tools()
            print(f"server {init.serverInfo.name} {init.serverInfo.version}, "
                  f"{len(tools.tools)} tools, {len(vectors)} vectors, endpoint {url}")
            latest = None
            for vector in vectors:
                args = dict(vector["input"])
                for key, value in list(args.items()):
                    if isinstance(value, str) and value.startswith("$LATEST+"):
                        if latest is None:
                            probe = await session.call_tool("base_block_time", {})
                            match = re.search(r"Latest block: (\d+)", _text(probe))
                            if not match:
                                raise RuntimeError("base_block_time gave no latest block; "
                                                   "cannot resolve $LATEST input")
                            latest = int(match.group(1))
                        args[key] = latest + int(value.split("+", 1)[1])
                try:
                    result = await session.call_tool(vector["tool"], args)
                    problems = _check(vector, bool(result.isError), _text(result))
                except Exception as exc:  # transport-level failure counts as a fail
                    problems = [f"call raised {type(exc).__name__}: {exc}"]
                if problems:
                    failed += 1
                    print(f"FAIL {vector['id']} ({vector['tool']} {args})")
                    for problem in problems:
                        print(f"     {problem}")
                else:
                    passed += 1
                    print(f"PASS {vector['id']}")
    print(f"\n{passed}/{passed + failed} vectors passed")
    return 0 if failed == 0 else 1


def main() -> int:
    args = sys.argv[1:]
    if args and args[0] == "--local":
        env = dict(os.environ, PORT=LOCAL_PORT)
        proc = subprocess.Popen(
            [sys.executable, os.path.join(HERE, "server.py"), "--http"],
            env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        try:
            deadline = time.time() + 30
            while time.time() < deadline:
                try:
                    resp = httpx.get(f"http://127.0.0.1:{LOCAL_PORT}/health", timeout=2)
                    if resp.status_code == 200:
                        service = resp.json().get("service")
                        if service != "manteclaw-mcp-lite":
                            print(f"port {LOCAL_PORT} is held by {service!r}, not "
                                  "manteclaw-mcp-lite; set TEST_PORT to a free port")
                            return 2
                        break
                except Exception:
                    time.sleep(0.5)
            return asyncio.run(run(f"http://127.0.0.1:{LOCAL_PORT}/mcp"))
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=10)
            except Exception:
                proc.kill()
    return asyncio.run(run(args[0] if args else LIVE_URL))


if __name__ == "__main__":
    sys.exit(main())
