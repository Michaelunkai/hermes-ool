"""Tail Hermes agent.log, append sanitized tool-failure events to
tool-events.jsonl. Covers already-running sessions (plugin covers new
ones). Only tool name/duration/error class - never content."""
import json
import os
import re
import time

AGENT = r"F:\backup\windowsapps\installed\hermes\home\logs\agent.log"
OUT = r"F:\backup\windowsapps\installed\hermes\logs\tool-events.jsonl"
PIDF = r"F:\backup\windowsapps\installed\hermes\logs\tool-log-tail.pid"
PAT = re.compile(r"Tool (\w+) returned error \(([\d.]+)s\)")
CDP = re.compile(r"CDP supervisor.*connect failed \(attempt (\d+)/")


def emit(tool, dur_ms, err):
    rec = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "event": "tool",
           "tool": tool, "cmd_type": None, "status": "error",
           "duration_ms": dur_ms, "result_bytes": None,
           "error_class": err, "source": "agentlog-tail"}
    try:
        with open(OUT, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, separators=(",", ":")) + "\n")
    except OSError:
        pass


def main():
    with open(PIDF, "w") as f:
        f.write(str(os.getpid()))
    pos = os.path.getsize(AGENT) if os.path.exists(AGENT) else 0
    while True:
        time.sleep(2)
        try:
            size = os.path.getsize(AGENT)
        except OSError:
            continue
        if size < pos:
            pos = 0
        if size == pos:
            continue
        try:
            with open(AGENT, encoding="utf-8", errors="ignore") as f:
                f.seek(pos)
                chunk = f.read()
                pos = f.tell()
        except OSError:
            continue
        for line in chunk.splitlines():
            m = PAT.search(line)
            if m:
                emit(m.group(1), int(float(m.group(2)) * 1000), "tool_error")
            elif CDP.search(line):
                emit("browser", None, "cdp_connect_failed")


if __name__ == "__main__":
    main()
