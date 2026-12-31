---
name: reverse-engineering
description: "Reverse-engineer binaries with Ghidra MCP plus capa/yara/rizin in ollama re-tools."
version: 1.0.0
platforms: [windows]
metadata:
  hermes:
    tags: [ghidra, re, binary, capa, yara]
---
# Reverse engineering (local)
- Primary: ghidra MCP server (pyghidra-mcp, project F:\backup\windowsapps\installed\ollama\re-tools\projects, name re). First call auto-restores Ghidra/RE venv on demand - can take minutes; warn Michael.
- CLI helpers live in F:\backup\windowsapps\installed\ollama\re-tools\bin (capa.cmd, yara64.cmd, rz-bin.cmd, jadx.cmd, ilspy.cmd, diec.cmd, floss.cmd, binwalk.cmd, upx.cmd).
- Work read-only on the target binary; write notes/outputs next to the analysis, never modify the sample.
- Summarize findings concretely: imports, strings, crypto, network indicators, packer, entry points.
