"""Persistent lessons system: learn from tool logs, never repeat mistakes.
Sanitized: only tool names, error classes, counts, durations. No prompts,
no URLs, no tokens, no file contents.
Usage: lessons_review.py <root>   root = hermes or unsloth folder
Reads:  <root>/logs/tool-events.jsonl (+ hermes home/logs/agent.log tail)
Writes: <root>/lessons/lessons.jsonl, <root>/lessons/LESSONS.md,
        hermes: capped auto-section in home/SOUL.md (loaded every session)
        unsloth: LESSONS.md injected by oool -p bridge system prompt
Dedupe by rule id; cap 200 lessons, SOUL/prompt section ~4000 chars.
"""
import sys, os, json, re, pathlib, collections, datetime

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
LESSONS_DIR = ROOT / "lessons"
LESSONS_DIR.mkdir(parents=True, exist_ok=True)
JSONL = LESSONS_DIR / "lessons.jsonl"
MD = LESSONS_DIR / "LESSONS.md"
STATE = LESSONS_DIR / "review-state.json"

# Deterministic pattern -> lesson rules (seeded from real 2026-12-31 failures)
RULES = [
    ("browser_cdp", r"cdp_connect_failed|CDP supervisor.*connect failed|WinError 1225",
     "Built-in browser tool CDP connect fails (no CDP browser running): do NOT retry it. Switch immediately to Playwright MCP (headless bundled chromium) for JS/interactive pages."),
    ("execute_code_quoting", r"execute_code.*(SyntaxError|unexpected EOF|matching)|unexpected EOF while looking for matching",
     "execute_code/terminal nested-quote code breaks (EOF/SyntaxError): write code to a .py/.ps1 file with the file tool and run it by path. Never inline complex quoted code."),
    ("terminal_bash_windows", r"terminal.*(unzip: command not found|/usr/bin/bash)|unzip: command not found",
     "Terminal here is Windows/PowerShell, not Linux bash: no unzip/apt/sudo. Use Expand-Archive, winget-free portable tools in tools\\bin, and PowerShell syntax."),
    ("web_extract_502", r"web_extract.*(502|error)",
     "web_extract can fail with HTTP 502 from origin: fall back to internet MCP web_fetch (trafilatura), then fetch-mcp, then Playwright MCP. Do not retry web_extract identically."),
    ("patch_mismatch", r"patch.*Could not find a match for old_string",
     "patch old_string must match exactly: read_file the target region first, copy exact text incl. whitespace, then patch. On mismatch re-read, never guess."),
    ("skill_manage_desc", r"skill_manage.*(Description|Refusing)",
     "skill_manage create/patch needs a valid short description and frontmatter name+description; check an existing SKILL.md format before creating."),
    ("path_mount", r"path is on mount|ValueError.*mount",
     "Cross-drive relative paths fail (F: vs E:): always use absolute paths and os.path.join with a single drive root."),
    ("ps_dollar_expand", r"\$_|expanded|0007",
     "Never put $_ or $var inside a double-quoted PowerShell command string passed to another shell; it expands early. Use single quotes or a .ps1 file by path."),
    ("ps_ascii", r"ParserError|Unexpected token.*ps1",
     "Keep .ps1 files pure ASCII (no em dashes/smart quotes): PowerShell 5.1 fails to parse non-ASCII scripts."),
    ("aria2_ipv6", r"aria2.*unreachable network|unreachable network",
     "aria2c fails on IPv6-unreachable hosts: always pass --disable-ipv6=true, fall back to direct download on failure (internet MCP media_download does both)."),
    ("ddgs_no_results", r"DDGSException|No results found",
     "ddgs default backend can return no results: use internet MCP web_search which falls back across backends (auto/duckduckgo/bing/brave/...)."),
    ("timeout_long", r"Command timed out|timed out after",
     "Long commands time out at default limits: set generous timeouts, run downloads/generations in background and poll output files, report progress."),
    ("http_403_block", r"\b403\b.*(Forbidden|blocked)|HTTP 403",
     "HTTP 403 from a site means automated access is blocked: do not use anti-bot/fingerprint bypass. Use a legitimate alternative source, official API, or ask Michael."),
    ("cap_web_search", r'"tool":\s*"web_search".*"status":\s*"ok"|tool web_search (completed|success)|web_search.*success',
     "Capability proven: web search works via built-in web_search (ddgs, no key) and internet MCP web_search. Use it first for current facts, cite URLs."),
    ("cap_web_fetch", r'"tool":\s*"web_fetch".*"status":\s*"ok"|tool web_fetch (completed|success)',
     "Capability proven: page reading works via internet MCP web_fetch (trafilatura markdown, PDF text). Use before browser automation for static pages."),
    ("cap_media_download", r'"tool":\s*"media_download".*"status":\s*"ok"|tool media_download (completed|success)',
     "Capability proven: media download works via internet MCP media_download (yt-dlp/gallery-dl/aria2c+ffmpeg) for own/authorized content; verify path/size/ffprobe."),
    ("cap_playwright", r'"tool":\s*"playwright".*"status":\s*"ok"|browser_navigate.*success',
     "Capability proven: Playwright MCP (headless isolated chromium, caps vision/pdf/devtools) handles JS/interactive pages; snapshot before clicking."),
]

SEED = [
    ("seed_search_first", "Search routing: web_search (ddgs) -> web_fetch -> fetch-mcp -> Playwright MCP. Fastest reliable tool first; cross-check important claims, cite URLs."),
    ("seed_verify_done", "Never claim done from component tests: verify exact path Michael will use, check file exists/size/duration, state what was not tested."),
    ("seed_no_retry_same", "Never retry an identical failing tool call more than once: read the actual error, change approach, then retry."),
    ("seed_legit_only", "Internet use is legitimate only: public/authorized content. No pirate decryptors, fingerprint spoofing, or anti-bot bypass."),
    ("seed_f_only", "Install only on F: inside the harness folder, env containment preserved, nothing on Windows boot, no reboot, do not kill Michael's sessions."),
]

def load_lessons():
    out = {}
    if JSONL.exists():
        for line in JSONL.read_text(encoding="utf-8", errors="ignore").splitlines():
            try:
                d = json.loads(line)
                out[d["id"]] = d
            except Exception:
                pass
    return out

def main():
    now = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    lessons = load_lessons()
    for lid, text in SEED:
        if lid not in lessons:
            lessons[lid] = {"id": lid, "text": text, "count": 1, "first": now, "last": now, "source": "seed"}
    # gather sanitized log text (new portion tracked by byte offset per file)
    state = {}
    if STATE.exists():
        try:
            state = json.loads(STATE.read_text(encoding="utf-8"))
        except Exception:
            state = {}
    candidates = [ROOT / "logs" / "tool-events.jsonl",
                  ROOT / "home" / "logs" / "agent.log",
                  ROOT / "home" / "logs" / "errors.log"]
    blob_parts = []
    for p in candidates:
        if not p.exists():
            continue
        size = p.stat().st_size
        off = int(state.get(str(p), 0))
        if off > size:
            off = 0
        with open(p, "rb") as f:
            f.seek(off)
            data = f.read(4_000_000)
        state[str(p)] = off + len(data)
        blob_parts.append(data.decode("utf-8", "ignore"))
    blob = "\n".join(blob_parts)
    # strip anything that could be sensitive before pattern matching counts only
    hits = 0
    for lid, pat, text in RULES:
        n = len(re.findall(pat, blob))
        if n:
            hits += n
            if lid in lessons:
                lessons[lid]["count"] = int(lessons[lid].get("count", 1)) + n
                lessons[lid]["last"] = now
                lessons[lid]["text"] = text
            else:
                lessons[lid] = {"id": lid, "text": text, "count": n, "first": now, "last": now, "source": "log-review"}
    # generic failure counter lesson
    try:
        events = []
        for l in (ROOT / "logs" / "tool-events.jsonl").read_text(encoding="utf-8", errors="ignore").splitlines():
            try:
                events.append(json.loads(l))
            except Exception:
                pass
        by_tool = collections.Counter(e.get("tool") for e in events if e.get("status") == "error")
        if by_tool:
            top = ", ".join("%s x%d" % kv for kv in by_tool.most_common(5))
            lessons["failure_hotspots"] = {"id": "failure_hotspots",
                "text": "Most frequent past tool failures: " + top + ". Slow down on these tools, apply the specific lessons above, verify before retrying.",
                "count": sum(by_tool.values()), "first": lessons.get("failure_hotspots", {}).get("first", now),
                "last": now, "source": "log-review"}
    except Exception:
        pass
    # cap: keep highest count + most recent, max 200
    items = sorted(lessons.values(), key=lambda d: (d.get("count", 0), d.get("last", "")), reverse=True)[:200]
    items_sorted = sorted(items, key=lambda d: d.get("count", 0), reverse=True)
    JSONL.write_text("\n".join(json.dumps(d, ensure_ascii=False) for d in items_sorted) + "\n", encoding="utf-8")
    md = ["# Learned lessons (auto, sanitized) - loaded every session",
          "Updated: " + now + " | lessons: %d | new log hits this review: %d" % (len(items_sorted), hits),
          "Rule: apply these before acting; never repeat a listed mistake; when a capability is proven here, reuse that exact route next time.", ""]
    for d in items_sorted:
        md.append("- [%s x%s] %s" % (d["id"], d.get("count", 1), d["text"]))
    MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    STATE.write_text(json.dumps(state), encoding="utf-8")
    # Hermes: inject capped section into SOUL.md (system prompt every session)
    soul = ROOT / "home" / "SOUL.md"
    if soul.exists():
        txt = soul.read_text(encoding="utf-8", errors="replace")
        section_lines = ["## Learned lessons (auto-updated, do not repeat these mistakes)"]
        total = 0
        for d in items_sorted:
            line = "- " + d["text"]
            if total + len(line) > 4000:
                break
            section_lines.append(line)
            total += len(line)
        section = "\n".join(section_lines) + "\n"
        if "## Learned lessons (auto-updated" in txt:
            txt = re.sub(r"## Learned lessons \(auto-updated.*?(?=\n## |\Z)", section.rstrip() + "\n", txt, flags=re.S)
        else:
            txt = txt.rstrip() + "\n\n" + section
        soul.write_text(txt, encoding="utf-8")
    print("lessons=%d hits=%d md=%s" % (len(items_sorted), hits, MD))
    return 0

if __name__ == "__main__":
    sys.exit(main())
