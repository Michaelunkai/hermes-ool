"""tool-log plugin: sanitized structured tool-event log for agents to read.

Logs ONLY: timestamp, event, tool name, command type (program name /
file extension / arg key names), status, duration_ms, result size,
error class. Never prompts, args values, file contents, URLs, secrets.
JSONL at <hermes>/logs/tool-events.jsonl, rotated at 5 MB, 3 kept.
"""
import json
import os
import re
import threading
import time

_LOG = r"F:\backup\windowsapps\installed\hermes\logs\tool-events.jsonl"
_MAX = 5 * 1024 * 1024
_KEEP = 3
_lock = threading.Lock()
_count = [0]


def _rotate():
    try:
        if os.path.getsize(_LOG) < _MAX:
            return
    except OSError:
        return
    for i in range(_KEEP, 0, -1):
        src = _LOG if i == 1 else "%s.%d" % (_LOG, i - 1)
        dst = "%s.%d" % (_LOG, i)
        try:
            if os.path.exists(dst):
                os.remove(dst)
            if os.path.exists(src):
                os.replace(src, dst)
        except OSError:
            pass


def _write(rec):
    rec["ts"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    line = json.dumps(rec, separators=(",", ":")) + "\n"
    with _lock:
        _count[0] += 1
        if _count[0] % 100 == 0:
            _rotate()
        try:
            os.makedirs(os.path.dirname(_LOG), exist_ok=True)
            with open(_LOG, "a", encoding="utf-8") as f:
                f.write(line)
        except OSError:
            pass


def _cmd_type(tool, args):
    if not isinstance(args, dict):
        return None
    if tool in ("terminal", "shell", "bash"):
        cmd = str(args.get("command") or args.get("cmd") or "").strip()
        if not cmd:
            return "empty"
        first = re.split(r"[\s;|&]+", cmd)[0]
        first = first.replace("\\", "/").rstrip("/").split("/")[-1]
        first = re.sub(r"[^A-Za-z0-9_.\-]", "", first)[:40]
        return first or "unknown"
    if tool in ("write_file", "read_file", "patch", "edit_file"):
        p = str(args.get("path") or args.get("file") or "")
        ext = os.path.splitext(p)[1].lower()
        return ext[:12] if ext else "noext"
    if tool == "execute_code":
        return str(args.get("language") or "code")[:20]
    keys = sorted(str(k)[:30] for k in args.keys())[:8]
    return ",".join(keys) if keys else None


def _post(tool_name=None, args=None, result=None, duration_ms=None,
          status=None, error_type=None, **kwargs):
    try:
        _write({
            "event": "tool",
            "tool": str(tool_name)[:60],
            "cmd_type": _cmd_type(str(tool_name), args),
            "status": str(status)[:30] if status else (
                "error" if error_type else "ok"),
            "duration_ms": int(duration_ms) if duration_ms else None,
            "result_bytes": len(result) if isinstance(result, str) else None,
            "error_class": str(error_type)[:60] if error_type else None,
        })
    except Exception:
        pass


def _session_start(**kwargs):
    _write({"event": "session_start"})


def _session_end(**kwargs):
    _write({"event": "session_end"})


def register(ctx):
    ctx.register_hook("post_tool_call", _post)
    for name, fn in (("on_session_start", _session_start),
                     ("on_session_end", _session_end)):
        try:
            ctx.register_hook(name, fn)
        except Exception:
            pass
    _write({"event": "tool_log_loaded"})
