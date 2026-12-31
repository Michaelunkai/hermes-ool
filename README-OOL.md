# ool - Hermes Agent harness (local Basalt)

Installed 2026-12-31. Route: git clone + uv. No pipe-to-shell installer used.

## Layout (all under F:\backup\windowsapps\installed\hermes)
- hermes-agent\   git clone of NousResearch/hermes-agent (shallow, HEAD 1eb8d7a 2026-12-30, v1.0.6)
- venv\           uv venv, Python 3.14.11, editable install hermes-agent[mcp]
- uv-python\      uv-managed CPython 3.14.11
- uv-cache\       uv cache
- home\           HERMES_HOME (config.yaml, skills, sessions, logs)
- appdata-local\ / appdata-roaming\ / tmp\   redirected LOCALAPPDATA/APPDATA/TEMP for ool runs
- ool.ps1         wrapper (env containment + Basalt ensure via ol.exe --ensure + hermes.exe)
- profile-backups\  both PowerShell profiles before the ool wrapper append (20261231-051220)

## Use
- ool                     interactive Hermes chat
- ool "prompt"            one-shot
- ool -p "prompt"         one-shot (ol parity)
- ool --version / status / doctor / mcp list / skills list

Profile function `ool` (PS7 + PS5.1) is a thin wrapper to ool.ps1. `ol` untouched.

## Model
Custom OpenAI-compatible provider: http://127.0.0.1:21434/v1
Model: Qwen4-35B-A3B-Uncensored-STQ-3.000bpw-16GB, context_length 131072.
Basalt is ensured on demand only (ol.exe --ensure). Nothing on boot.
If a game/media GPU lock is held, ensure waits - ool waits with it.

## MCP (28, from .claude.json names/commands only, no secrets copied)
media-gen (eager), ghidra (lazy, auto-restore on first call), plus websearch,
computer-use-mcp, playwright, shadcn, chrome-devtools, context7, lighthouse,
figma, crosswalk, gemini, codegraph, maestro, mobile-mcp, serena, connect,
pc-control, multiagents-orch, token-savior, deepwiki, markitdown, exa-free,
hf-hub, arxiv, wikipedia, grep-app, daymark (all lazy).
Note: figma/crosswalk OAuth and token-savior env were NOT copied; those may need
re-auth inside ool. LOCALAPPDATA/APPDATA redirection also means ool MCP children
do not see the real AppData.

## Skills (home\skills)
song, video, reverse-engineering, prompt, reverse.
Slash note: /prompt name is taken by a Hermes built-in; use /skill prompt.

## Update
cd hermes-agent; git pull; then uv pip install --python ..\venv\Scripts\python.exe -e ".[mcp]"
(with UV_CACHE_DIR etc. set - or just run ool update). updates.check is false in
config.yaml so startup never waits on a git ls-remote check.

## Uninstall
Remove the `ool` function lines from both profiles (backups in profile-backups\)
and delete this folder. Nothing on C:, nothing on boot.

## Internet stack (2026-12-31 perfection pass)
- Built-in web: search_backend=ddgs (no key), extract_backend=firecrawl, 30k char limit.
- internet MCP (eager, 30th MCP): web_search (ddgs multi-backend fallback),
  web_fetch (trafilatura/PDF), rss_fetch, media_info, media_download
  (yt-dlp/gallery-dl/aria2c/direct) - tools\internet\internet_mcp.py
- Skill: home\skills\web\internet (routing + execute_code quoting guidance);
  same routing appended to home\SOUL.md so every default session has it.
- tools\bin: aria2c 1.37.0 (official zip, SHA256 verified), gallery-dl.cmd,
  yt-dlp 2026.12.12, ffmpeg/ffprobe, N_m3u8DL-RE (authorized manifests only).
- venv pkgs: ddgs, trafilatura, feedparser, gallery-dl, yt-dlp, bs4,
  markdownify, pypdf, readability-lxml.
- Playwright MCP: headless+isolated+caps vision/pdf/devtools, bundled chromium
  in tools\playwright-browsers (PLAYWRIGHT_BROWSERS_PATH set by ool.ps1 + MCP env).
- Downloads default: hermes\downloads. Legitimate public/authorized content only.
- Backups: config.yaml.bak-internet-*, ool.ps1.bak-internet-*, SOUL.md.bak-internet-*

## Real-time progress (2026-12-31)
- Every ool run: checklist ([x] model ready [ ] thinking/tools [ ] answer), spinner + elapsed + phase (reading prompt/thinking/writing tool call/answering) + live tok/s + last tool name, in window title always and stderr for -p/chat (TUI keeps title only so UI is not corrupted). Sanitized: no prompt/content in progress lines.
