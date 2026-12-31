# Legitimate media stack (hermes folder only)

Installed in tools\bin and added to PATH by ool.ps1:
- ffmpeg.exe / ffprobe.exe 9.1 (mux/merge, -c copy lossless)
- yt-dlp.exe (generic extraction for content you own / are authorized to download)
- N_m3u8DL-RE.exe v0.6.0-beta (HLS/DASH downloader for authorized streams)

MCP (tools\mcp, node):
- playwright: @playwright/mcp (browser automation, accessibility snapshots)
- fetch-mcp: mcp-fetch-server (HTTP fetch HTML/Markdown/JSON/text, custom headers, proxy)

Python: httpx in venv for authorized HTTP APIs.

Use only for content you own or are authorized to access/download.
