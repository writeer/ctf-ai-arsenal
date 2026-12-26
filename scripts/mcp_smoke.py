#!/usr/bin/env python3
"""通用 MCP stdio 冒烟测试。

用法:
    python scripts/mcp_smoke.py --cwd vendor/Dest1ny-Sec__Des-CTF-Knowledge \
        -- "python mcp/server.py" --call health --call 'search {"query":"反序列化"}'

流程: initialize -> notifications/initialized -> tools/list -> 逐个 tools/call。
退出码 0 表示握手、tools/list 与至少一个 tools/call 均收到非错误响应。
"""
import argparse
import json
import os
import subprocess
import sys
import threading
import time


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cwd", default=".")
    ap.add_argument("--timeout", type=float, default=30.0)
    ap.add_argument("--call", action="append", default=[], help="工具名 或 工具名 JSON参数")
    ap.add_argument("command", nargs=argparse.REMAINDER)
    args = ap.parse_args()
    cmd = args.command
    if cmd and cmd[0] == "--":
        cmd = cmd[1:]
    if not cmd:
        ap.error("缺少要启动的 MCP server 命令")

    proc = subprocess.Popen(cmd, cwd=args.cwd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True, encoding="utf-8", shell=False)
    responses = {}

    def reader():
        for line in proc.stdout:
            line = line.strip()
            if not line.startswith("{"):
                continue
            try:
                msg = json.loads(line)
            except Exception:
                continue
            if "id" in msg:
                responses[msg["id"]] = msg

    th = threading.Thread(target=reader, daemon=True)
    th.start()

    def send(obj):
        proc.stdin.write(json.dumps(obj, ensure_ascii=False) + "\n")
        proc.stdin.flush()

    def wait(rid, timeout=None):
        t0 = time.time()
        while rid not in responses and time.time() - t0 < (timeout or args.timeout):
            time.sleep(0.05)
        return responses.get(rid)

    send({"jsonrpc": "2.0", "id": 1, "method": "initialize",
          "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                     "clientInfo": {"name": "ctf-ai-arsenal-smoke", "version": "0.1"}}})
    init = wait(1)
    if not init:
        print("FAIL initialize: no response"); proc.kill(); sys.exit(1)
    print("initialize ok:", (init.get("result") or {}).get("serverInfo"))
    send({"jsonrpc": "2.0", "method": "notifications/initialized"})

    send({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    tl = wait(2)
    tools = [t.get("name") for t in ((tl or {}).get("result") or {}).get("tools", [])]
    print("tools/list ok: %d tools: %s" % (len(tools), ", ".join(tools[:30])))

    ok = bool(tools)
    for i, spec in enumerate(args.call, start=3):
        parts = spec.split(" ", 1)
        name = parts[0]
        arguments = {}
        if len(parts) > 1:
            arguments = json.loads(parts[1])
        send({"jsonrpc": "2.0", "id": i, "method": "tools/call",
              "params": {"name": name, "arguments": arguments}})
        r = wait(i)
        if not r or "error" in r:
            print("call %s FAIL: %s" % (name, r))
            ok = False
            continue
        content = (r.get("result") or {}).get("content") or []
        text = "".join(c.get("text", "") for c in content if isinstance(c, dict))
        print("call %s ok: %s" % (name, text[:300].replace("\n", " ")))
    proc.kill()
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
