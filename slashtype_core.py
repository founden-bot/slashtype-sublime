# -*- coding: utf-8 -*-
"""
Core snippet storage, /keyword matching, placeholder expansion, and HTTPS sync
for Slashtype for Sublime Text (Python 3.3+ compatible for Sublime Text 3 & 4).
"""
import datetime
import json
import os
import re
import stat
import urllib.error
import urllib.parse
import urllib.request

VERSION = "1.0.0"
FREE_SNIPPET_LIMIT = 20
DEFAULT_API_BASE = "https://slashtype.co"
KEY_PATTERN = re.compile(r"^sla_[A-Za-z0-9_-]{20,}$")
KEYWORD_PATTERN = re.compile(r"^/[a-z0-9][a-z0-9._-]{1,39}$")
TRIGGER_PATTERN = re.compile(r"(?:^|[\s(\[{<\"'])(/[a-z0-9][a-z0-9._-]{0,39})$")

DEFAULT_STARTERS = [
    {
        "keyword": "/pr",
        "name": "Pull request summary",
        "text": "## Summary\n- \n\n## Verification\n- Tested locally in {filename}\n- Date: {date}",
    },
    {
        "keyword": "/review",
        "name": "Code review note",
        "text": "Looks good overall. One small question on {filename} before merging:\n\n> {selection}",
    },
    {
        "keyword": "/bug",
        "name": "Bug report",
        "text": "**File:** {filename}\n**Observed:** {selection}\n**Expected:** \n**Steps to reproduce:**\n1. ",
    },
    {
        "keyword": "/standup",
        "name": "Daily standup",
        "text": "Standup ({date}):\n- Yesterday: \n- Today: \n- Blockers: None",
    },
]


def store_dir(base_dir=None):
    root = base_dir if base_dir else os.path.join(os.path.expanduser("~"), ".slashtype")
    if not os.path.isdir(root):
        os.makedirs(root, exist_ok=True)
        try:
            os.chmod(root, 0o700)
        except OSError:
            pass
    return root


def snippets_path(base_dir=None):
    return os.path.join(store_dir(base_dir), "sublime-snippets.json")


def key_path(base_dir=None):
    return os.path.join(store_dir(base_dir), "sublime-key")


def validate_keyword(raw):
    if not isinstance(raw, str):
        return None
    val = raw.strip().lower()
    if val and not val.startswith("/"):
        val = "/" + val
    if not KEYWORD_PATTERN.match(val):
        return None
    return val


def extract_trigger(line_prefix):
    """
    Return (keyword_prefix, start_col) when line_prefix ends with a standalone /keyword
    (start of line or preceded by whitespace or opening punctuation). Ignores URLs and paths.
    """
    if not line_prefix:
        return None
    m = TRIGGER_PATTERN.search(line_prefix)
    if not m:
        return None
    kw = m.group(1)
    start_col = m.start(1)
    return kw, start_col


def expand_placeholders(text, context=None, now=None):
    ctx = context or {}
    dt = now or datetime.datetime.now()
    out = str(text or "")
    replacements = {
        "{filename}": str(ctx.get("filename") or "untitled"),
        "{selection}": str(ctx.get("selection") or ""),
        "{clipboard}": str(ctx.get("clipboard") or ""),
        "{date}": dt.strftime("%Y-%m-%d"),
        "{time}": dt.strftime("%H:%M"),
    }
    for token, value in replacements.items():
        if token in out:
            out = out.replace(token, value)
    return out


def normalize_snippets(rows):
    seen = set()
    clean = []
    for row in rows or []:
        if not isinstance(row, dict):
            continue
        kw = validate_keyword(row.get("keyword", ""))
        body = str(row.get("text") or "")
        if not kw or not body or kw in seen:
            continue
        seen.add(kw)
        name = str(row.get("name") or kw[1:]).strip() or kw[1:]
        clean.append({"keyword": kw, "name": name, "text": body})
    return clean


def load_local_snippets(base_dir=None):
    path = snippets_path(base_dir)
    if not os.path.isfile(path):
        save_local_snippets(DEFAULT_STARTERS, base_dir=base_dir)
        return list(DEFAULT_STARTERS)
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        rows = data.get("snippets") if isinstance(data, dict) else data
        clean = normalize_snippets(rows)
        return clean if clean else list(DEFAULT_STARTERS)
    except Exception:
        return list(DEFAULT_STARTERS)


def save_local_snippets(snippets, base_dir=None):
    path = snippets_path(base_dir)
    clean = normalize_snippets(snippets)
    payload = {"version": 1, "snippets": clean}
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2, ensure_ascii=False)
    os.replace(tmp, path)
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass
    return clean


def add_local_snippet(keyword, name, text, base_dir=None):
    kw = validate_keyword(keyword)
    if not kw:
        return {"ok": False, "error": "Keyword must start with / and use 2-40 letters, digits, dots, hyphens, or underscores."}
    body = str(text or "").strip()
    if not body:
        return {"ok": False, "error": "Snippet body cannot be empty."}
    title = str(name or kw[1:]).strip() or kw[1:]
    current = load_local_snippets(base_dir=base_dir)
    for idx, item in enumerate(current):
        if item["keyword"] == kw:
            current[idx] = {"keyword": kw, "name": title, "text": body}
            save_local_snippets(current, base_dir=base_dir)
            return {"ok": True, "updated": True, "count": len(current)}
    if len(current) >= FREE_SNIPPET_LIMIT:
        return {
            "ok": False,
            "limited": True,
            "error": "Free offline limit ({0} snippets) reached. Connect a Personal or Team library at https://slashtype.co/pricing for unlimited snippets.".format(FREE_SNIPPET_LIMIT),
        }
    current.append({"keyword": kw, "name": title, "text": body})
    save_local_snippets(current, base_dir=base_dir)
    return {"ok": True, "updated": False, "count": len(current)}


def load_api_key(base_dir=None):
    path = key_path(base_dir)
    if not os.path.isfile(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as fh:
            val = fh.read().strip()
        return val if KEY_PATTERN.match(val) else None
    except OSError:
        return None


def save_api_key(api_key, base_dir=None):
    val = str(api_key or "").strip()
    if not KEY_PATTERN.match(val):
        raise ValueError("Invalid Slashtype app key format (expected sla_...).")
    path = key_path(base_dir)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    try:
        os.write(fd, (val + "\n").encode("utf-8"))
    finally:
        os.close(fd)
    try:
        os.chmod(path, stat.S_IRUSR | stat.S_IWUSR)
    except OSError:
        pass
    return path


def clear_api_key(base_dir=None):
    path = key_path(base_dir)
    if os.path.isfile(path):
        os.remove(path)
        return True
    return False


def safe_api_base(api_base):
    raw = str(api_base or DEFAULT_API_BASE).strip().rstrip("/")
    parsed = urllib.parse.urlparse(raw)
    if parsed.scheme == "https" and parsed.netloc:
        return raw
    if parsed.scheme == "http" and parsed.hostname in ("127.0.0.1", "localhost"):
        return raw
    return DEFAULT_API_BASE


def sync_library(api_base, api_key, base_dir=None, timeout=10):
    base = safe_api_base(api_base)
    url = base + "/api/v1/snippets"
    req = urllib.request.Request(
        url,
        method="GET",
        headers={
            "Authorization": "Bearer " + str(api_key).strip(),
            "Accept": "application/json",
            "User-Agent": "Slashtype-Sublime/" + VERSION,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8")
            payload = json.loads(raw)
    except urllib.error.HTTPError as exc:
        body = ""
        try:
            body = exc.read().decode("utf-8", "replace")[:200]
        except Exception:
            pass
        return {"ok": False, "status": exc.code, "error": "Sync failed (HTTP {0}): {1}".format(exc.code, body)}
    except Exception as exc:
        return {"ok": False, "status": 0, "error": "Sync failed: {0}".format(exc)}

    rows = payload.get("snippets") if isinstance(payload, dict) else []
    clean = normalize_snippets(rows)
    if clean:
        save_local_snippets(clean, base_dir=base_dir)
    return {"ok": True, "count": len(clean), "snippets": clean}


def push_snippet(api_base, api_key, keyword, name, text, timeout=10):
    kw = validate_keyword(keyword)
    if not kw:
        return {"ok": False, "error": "Invalid /keyword format."}
    base = safe_api_base(api_base)
    url = base + "/api/v1/snippets"
    body = json.dumps({"keyword": kw, "name": str(name or kw[1:]).strip(), "text": str(text or "")}).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        method="POST",
        headers={
            "Authorization": "Bearer " + str(api_key).strip(),
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "Slashtype-Sublime/" + VERSION,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return {"ok": True, "data": data}
    except urllib.error.HTTPError as exc:
        msg = ""
        try:
            msg = exc.read().decode("utf-8", "replace")[:200]
        except Exception:
            pass
        return {"ok": False, "status": exc.code, "error": "Save failed (HTTP {0}): {1}".format(exc.code, msg)}
    except Exception as exc:
        return {"ok": False, "status": 0, "error": "Save failed: {0}".format(exc)}
