# Learned lessons (auto, sanitized) - loaded every session
Updated: 2026-12-31T17:43:22+02:00 | lessons: 17 | new log hits this review: 12
Rule: apply these before acting; never repeat a listed mistake; when a capability is proven here, reuse that exact route next time.

- [browser_cdp x146] Built-in browser tool CDP connect fails (no CDP browser running): do NOT retry it. Switch immediately to Playwright MCP (headless bundled chromium) for JS/interactive pages.
- [failure_hotspots x106] Most frequent past tool failures: terminal x41, execute_code x32, browser x20, skill_manage x4, web_extract x3. Slow down on these tools, apply the specific lessons above, verify before retrying.
- [cap_web_search x39] Capability proven: web search works via built-in web_search (ddgs, no key) and internet MCP web_search. Use it first for current facts, cite URLs.
- [execute_code_quoting x17] execute_code/terminal nested-quote code breaks (EOF/SyntaxError): write code to a .py/.ps1 file with the file tool and run it by path. Never inline complex quoted code.
- [web_extract_502 x14] web_extract can fail with HTTP 502 from origin: fall back to internet MCP web_fetch (trafilatura), then fetch-mcp, then Playwright MCP. Do not retry web_extract identically.
- [patch_mismatch x8] patch old_string must match exactly: read_file the target region first, copy exact text incl. whitespace, then patch. On mismatch re-read, never guess.
- [terminal_bash_windows x6] Terminal here is Windows/PowerShell, not Linux bash: no unzip/apt/sudo. Use Expand-Archive, winget-free portable tools in tools\bin, and PowerShell syntax.
- [skill_manage_desc x6] skill_manage create/patch needs a valid short description and frontmatter name+description; check an existing SKILL.md format before creating.
- [timeout_long x4] Long commands time out at default limits: set generous timeouts, run downloads/generations in background and poll output files, report progress.
- [cap_media_download x3] Capability proven: media download works via internet MCP media_download (yt-dlp/gallery-dl/aria2c+ffmpeg) for own/authorized content; verify path/size/ffprobe.
- [path_mount x2] Cross-drive relative paths fail (F: vs E:): always use absolute paths and os.path.join with a single drive root.
- [ps_dollar_expand x2] Never put $_ or $var inside a double-quoted PowerShell command string passed to another shell; it expands early. Use single quotes or a .ps1 file by path.
- [seed_search_first x1] Search routing: web_search (ddgs) -> web_fetch -> fetch-mcp -> Playwright MCP. Fastest reliable tool first; cross-check important claims, cite URLs.
- [seed_verify_done x1] Never claim done from component tests: verify exact path Michael will use, check file exists/size/duration, state what was not tested.
- [seed_no_retry_same x1] Never retry an identical failing tool call more than once: read the actual error, change approach, then retry.
- [seed_legit_only x1] Internet use is legitimate only: public/authorized content. No pirate decryptors, fingerprint spoofing, or anti-bot bypass.
- [seed_f_only x1] Install only on F: inside the harness folder, env containment preserved, nothing on Windows boot, no reboot, do not kill Michael's sessions.
