"""Summarize tool-events.jsonl: counts, failures, slow tools. No content."""
import collections
import json
import os
import sys

path = sys.argv[1] if len(sys.argv) > 1 else r"F:\backup\windowsapps\installed\hermes\logs\tool-events.jsonl"
tools = collections.Counter()
fails = collections.Counter()
slow = []
total = 0
for p in [path + ".3", path + ".2", path + ".1", path]:
    if not os.path.exists(p):
        continue
    with open(p, encoding="utf-8", errors="ignore") as f:
        for line in f:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r.get("event") != "tool":
                continue
            total += 1
            t = r.get("tool") or "?"
            tools[t] += 1
            if r.get("status") not in (None, "ok", "success"):
                fails[(t, r.get("cmd_type"), r.get("error_class") or r.get("status"))] += 1
            if (r.get("duration_ms") or 0) > 30000:
                slow.append((r["duration_ms"], t, r.get("cmd_type")))
print("total tool events:", total)
print("by tool:", dict(tools.most_common()))
print("failures:")
for k, v in fails.most_common(20):
    print(" ", v, k)
print("slow >30s:", sorted(slow, reverse=True)[:10])
