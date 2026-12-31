---
name: internet
description: Search, scrape, browse and download from the internet (public/authorized content) with the fastest reliable tool first. Use for any web search, page reading, RSS, browser automation, or media/file download task.
---

# Internet - default routing (every session)

Legitimate use only: public pages and own/authorized content. No pirate-stream
decryptors, no TLS/Cloudflare fingerprint spoofing, no anti-bot/CAPTCHA bypass
for unauthorized content. If a site blocks automated access, say so and use a
legitimate alternative source or ask Michael.

## Search
1. `web_search` built-in (backend: ddgs, no key) or internet MCP `web_search`.
2. For docs/code: context7, deepwiki, grep-app, exa-free MCPs. For papers: arxiv.
   For facts: wikipedia MCP. Cross-check important claims on 2 sources, cite URLs.

## Read / scrape a page (fastest first)
1. internet MCP `web_fetch` (trafilatura markdown; PDF text too) - default.
2. Built-in `web_extract` (extract backend configured) for multi-URL.
3. fetch-mcp `fetch` tool.
4. JS-heavy / interactive: Playwright MCP (browser_navigate, browser_snapshot,
   browser_click, browser_type). Chrome DevTools MCP for console/network/perf.
5. Built-in browser tool needs a CDP browser running; if CDP connect fails,
   do NOT retry it repeatedly - switch to Playwright MCP immediately.
Respect robots/rate limits: 1 req/sec per host, cache results, no hammering.

## RSS / monitoring
internet MCP `rss_fetch` for feeds. For change monitoring save last-seen state
to a file under the hermes folder and diff.

## Download media / files (own or authorized only)
Tools are on PATH (tools\bin): yt-dlp, ffmpeg, ffprobe, gallery-dl, aria2c.
Or use internet MCP `media_info` (probe first) then `media_download`.
- Video/audio from a platform URL: `yt-dlp --no-playlist -f "bv*+ba/b" --merge-output-format mp4 URL`
  Audio only: `yt-dlp -x --audio-format mp3 URL`. Subtitles: `--write-subs --write-auto-subs --sub-langs en,he`.
  Probe first: `yt-dlp -j URL` or `-F URL`. Playlists only when asked.
- Image galleries / artist pages: `gallery-dl -d OUTDIR URL` (probe: `--dump-json`).
- Direct file / large file: `aria2c -x 8 -s 8 -d OUTDIR URL` (resumable). Small: curl/Invoke-WebRequest.
- HLS/DASH manifest of own/authorized stream: yt-dlp handles most; N_m3u8DL-RE is in tools\bin for authorized manifests.
- Convert/trim/extract: ffmpeg. Verify with ffprobe and report path + size + duration.
Default save dir: F:\backup\windowsapps\installed\hermes\downloads (or the folder Michael named).
Always verify the file exists, is non-trivial size, and plays/probes before claiming done.

## execute_code / terminal failure avoidance (from tool logs)
- Do NOT inline complex code with nested quotes in execute_code or terminal.
  Write a .py/.ps1 file with the file tool first, then run it by path.
- PowerShell: never put $_ or $var inside a double-quoted command string passed
  to another shell - it gets expanded early. Use single quotes or a .ps1 file.
- Keep .ps1 files pure ASCII (no em dashes/smart quotes) - PS 5.1 fails to parse otherwise.
- Python on Windows: open files with encoding="utf-8", print with PYTHONUTF8=1 (already set).
- One command at a time; check exit code; read the actual error before retrying.
  Never retry the identical failing call more than once - change approach.
- Long downloads/generations: run with a generous timeout and poll the output
  file/log instead of blocking blind; report progress.

## Verify before claiming
Search: show sources. Scrape: quote the extracted fact + URL. Download: path,
bytes, ffprobe duration. Browser: snapshot text proving the state.
