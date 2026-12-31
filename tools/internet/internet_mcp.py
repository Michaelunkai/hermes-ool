"""Local internet tools MCP server (stdio). Legitimate public/authorized use only.
Tools: web_search (DDGS, no key), web_fetch (readable extract), rss_fetch,
media_info, media_download (yt-dlp/gallery-dl/aria2/direct, own/authorized content).
No anti-bot bypass, no fingerprint spoofing, no DRM/stream decryptors.
"""
import os, re, sys, json, subprocess, pathlib, urllib.request, urllib.parse

ROOT = pathlib.Path(os.environ.get("INTERNET_TOOLS_ROOT", pathlib.Path(__file__).resolve().parents[2]))
BIN = ROOT / "tools" / "bin"
DOWNLOADS = ROOT / "downloads"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) HermesInternetTools/1.0"

def _log_event(tool, ok, err=""):
    try:
        import datetime
        p = ROOT / "logs" / "tool-events.jsonl"
        p.parent.mkdir(parents=True, exist_ok=True)
        rec = {"ts": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
               "event": "tool", "tool": tool, "status": "ok" if ok else "error",
               "error_class": (err[:80] if err else None), "source": "internet-mcp"}
        with open(p, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")
    except Exception:
        pass

def _clip(s, n=20000):
    s = s or ""
    return s if len(s) <= n else s[:n] + "\n[TRUNCATED %d chars]" % (len(s)-n)

def web_search(query: str, max_results: int = 8) -> str:
    """Search the web (DuckDuckGo via ddgs, no API key). Returns title/url/snippet list."""
    try:
        from ddgs import DDGS
    except Exception:
        from duckduckgo_search import DDGS  # type: ignore
    out = []
    errors = []
    for backend in ("duckduckgo", "brave", "auto", "bing", "yandex", "mojeek"):
        try:
            with DDGS() as d:
                try:
                    results = list(d.text(query, max_results=max(1, min(int(max_results), 20)), backend=backend))
                except TypeError:
                    results = list(d.text(query, max_results=max(1, min(int(max_results), 20))))
            for r in results:
                out.append({"title": r.get("title"), "url": r.get("href") or r.get("url"), "snippet": r.get("body")})
            if out:
                break
        except Exception as e:
            errors.append("%s: %s" % (backend, e))
    if not out:
        return json.dumps({"results": [], "errors": errors}, ensure_ascii=False, indent=1)
    return json.dumps(out, ensure_ascii=False, indent=1)

def web_fetch(url: str, max_chars: int = 20000) -> str:
    """Fetch a public URL and return readable text/markdown (trafilatura, fallback html strip)."""
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,application/xhtml+xml,text/plain,*/*"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        ctype = resp.headers.get_content_type()
        raw = resp.read(5_000_000)
        final = resp.geturl()
    if ctype in ("application/pdf",) or url.lower().split("?")[0].endswith(".pdf"):
        try:
            import io
            from pypdf import PdfReader
            reader = PdfReader(io.BytesIO(raw))
            text = "\n".join((p.extract_text() or "") for p in reader.pages[:50])
            return _clip("URL: %s\n\n%s" % (final, text), int(max_chars))
        except Exception as e:
            return "PDF fetch ok (%d bytes) but extract failed: %s" % (len(raw), e)
    html = raw.decode("utf-8", "replace")
    text = None
    try:
        import trafilatura
        text = trafilatura.extract(html, url=final, include_links=True, include_tables=True, output_format="markdown")
    except Exception:
        text = None
    if not text:
        try:
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(html, "html.parser")
            for t in soup(["script", "style", "noscript", "svg"]):
                t.decompose()
            title = soup.title.string.strip() if soup.title and soup.title.string else ""
            text = (title + "\n\n" + soup.get_text("\n")).strip()
            text = re.sub(r"\n{3,}", "\n\n", text)
        except Exception:
            text = re.sub(r"<[^>]+>", " ", html)
    return _clip("URL: %s\n\n%s" % (final, text or ""), int(max_chars))

def rss_fetch(url: str, max_items: int = 20) -> str:
    """Fetch an RSS/Atom feed and return latest items as JSON."""
    import feedparser
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = resp.read(5_000_000)
    feed = feedparser.parse(data)
    items = []
    for e in feed.entries[:max(1, min(int(max_items), 50))]:
        items.append({"title": getattr(e, "title", None), "link": getattr(e, "link", None),
                      "published": getattr(e, "published", None),
                      "summary": _clip(re.sub(r"<[^>]+>", " ", getattr(e, "summary", "") or ""), 500)})
    return json.dumps({"feed_title": feed.feed.get("title"), "items": items}, ensure_ascii=False, indent=1)

def _which(name):
    for cand in [BIN / (name + ".exe"), BIN / name]:
        if cand.exists():
            return str(cand)
    import shutil
    return shutil.which(name)

def media_info(url: str) -> str:
    """Probe media at URL with yt-dlp (metadata only, no download). Own/authorized content."""
    exe = _which("yt-dlp")
    if not exe:
        return "yt-dlp not found in tools/bin or PATH"
    r = subprocess.run([exe, "--no-playlist", "-j", "--no-warnings", url], capture_output=True, text=True, timeout=180)
    if r.returncode != 0:
        return "yt-dlp probe failed: " + _clip((r.stderr or r.stdout), 2000)
    try:
        d = json.loads(r.stdout.splitlines()[0])
        keep = {k: d.get(k) for k in ("id", "title", "extractor", "duration", "uploader", "webpage_url", "ext", "filesize_approx")}
        keep["formats"] = len(d.get("formats") or [])
        return json.dumps(keep, ensure_ascii=False, indent=1)
    except Exception:
        return _clip(r.stdout, 3000)

def media_download(url: str, kind: str = "auto", out_dir: str = "") -> str:
    """Download own/authorized media. kind: auto|video|audio|gallery|file.
    video/audio -> yt-dlp (+ffmpeg), gallery -> gallery-dl, file -> aria2c/curl direct.
    Saves under <root>/downloads unless out_dir given. Returns saved paths."""
    dest = pathlib.Path(out_dir) if out_dir else DOWNLOADS
    dest.mkdir(parents=True, exist_ok=True)
    before = {str(p) for p in dest.rglob("*") if p.is_file()}
    kind = (kind or "auto").lower()
    if kind == "auto":
        kind = "file" if re.search(r"\.(zip|pdf|mp3|mp4|mkv|webm|jpg|jpeg|png|gif|webp|txt|epub|iso|exe|msi)(\?|$)", url, re.I) else "video"
    if kind in ("video", "audio"):
        exe = _which("yt-dlp")
        if not exe:
            return "yt-dlp not found"
        args = [exe, "--no-playlist", "--no-warnings", "--restrict-filenames",
                "-o", str(dest / "%(title).120s [%(id)s].%(ext)s")]
        ff = _which("ffmpeg")
        if ff:
            args += ["--ffmpeg-location", str(pathlib.Path(ff).parent)]
        if kind == "audio":
            args += ["-x", "--audio-format", "mp3"]
        else:
            args += ["-f", "bv*+ba/b", "--merge-output-format", "mp4"]
        args.append(url)
        r = subprocess.run(args, capture_output=True, text=True, timeout=1800)
    elif kind == "gallery":
        exe = _which("gallery-dl") or sys.executable
        args = [exe, "-d", str(dest), url] if exe != sys.executable else [exe, "-m", "gallery_dl", "-d", str(dest), url]
        r = subprocess.run(args, capture_output=True, text=True, timeout=1800)
    else:
        exe = _which("aria2c")
        r = None
        if exe:
            r = subprocess.run([exe, "-x", "8", "-s", "8", "--disable-ipv6=true", "-d", str(dest),
                                "--auto-file-renaming=false", "--allow-overwrite=true", url],
                               capture_output=True, text=True, timeout=1800)
            if r.returncode != 0:
                r = None  # fall through to direct download
        if r is None:
            name = pathlib.Path(urllib.parse.urlparse(url).path).name or "download.bin"
            target = dest / name
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=600) as resp, open(target, "wb") as f:
                while True:
                    chunk = resp.read(1 << 20)
                    if not chunk:
                        break
                    f.write(chunk)
            r = subprocess.CompletedProcess([], 0, stdout="direct download ok", stderr="")
    after = sorted({str(p) for p in dest.rglob("*") if p.is_file()} - before)
    sizes = {p: pathlib.Path(p).stat().st_size for p in after}
    return json.dumps({"exit": r.returncode, "kind": kind, "saved": sizes,
                       "tail": _clip((r.stdout or "") + (r.stderr or ""), 1500)}, ensure_ascii=False, indent=1)

def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--selftest":
        print(web_search("Hermes Agent NousResearch", 3)[:800])
        print(web_fetch("https://example.com", 500))
        return
    from mcp.server.fastmcp import FastMCP
    mcp = FastMCP("internet")
    import functools
    for fn in (web_search, web_fetch, rss_fetch, media_info, media_download):
        @functools.wraps(fn)
        def wrapped(*a, _fn=fn, **kw):
            try:
                r = _fn(*a, **kw)
                _log_event(_fn.__name__, True)
                return r
            except Exception as e:
                _log_event(_fn.__name__, False, type(e).__name__)
                raise
        mcp.tool()(wrapped)
    mcp.run()

if __name__ == "__main__":
    main()
