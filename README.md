# hermes-ool

Michael's Hermes Agent (NousResearch) harness setup for the best local uncensored model via Basalt.

- Run: `F:\backup\windowsapps\installed\hermes\ool.cmd` or `ool` in PowerShell
- Always live tokens/sec (window title + stderr, from Basalt /metrics)
- Full permissions: --yolo, approvals.mode off, hooks auto-accept, 28 MCP servers, 42 skills
- Best-model auto-check shared with ol (background, never delays startup, auto-syncs model name)
- Everything contained in F:\backup\windowsapps\installed\hermes (no C: leftovers, nothing on boot)

This repo contains wrapper/config/skills only - no secrets, venv, caches, or model weights.
