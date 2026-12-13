"""Privacy-safe worker identity and log redaction helpers."""
import re
import uuid
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

_SECRET_KEYS=re.compile(r"(authorization|token|secret|password|api[_-]?key|service[_-]?role|cookie)",re.I)
_BEARER=re.compile(r"(?i)bearer\s+[A-Za-z0-9._~+/=-]+")
_URL=re.compile(r"https?://[^\s'\"<>]+")

def ephemeral_worker_id(prefix="worker"):
    """Return a random per-process identifier; never use hostnames or user identifiers."""
    return f"{prefix}-{uuid.uuid4().hex[:10]}"

def redact_url(url):
    try:
        parts=urlsplit(url)
        safe_query=[(k,"[REDACTED]" if _SECRET_KEYS.search(k) else v) for k,v in parse_qsl(parts.query,keep_blank_values=True)]
        return urlunsplit((parts.scheme,parts.netloc,parts.path,urlencode(safe_query), ""))
    except Exception:
        return "[URL REDACTED]"

def redact_text(value,max_length=700):
    text=_BEARER.sub("Bearer [REDACTED]",str(value))
    text=_URL.sub(lambda m:redact_url(m.group(0)),text)
    text=re.sub(r"(?i)(password|secret|token|api[_-]?key|service[_-]?role)\s*[:=]\s*[^\s,;]+",r"\1=[REDACTED]",text)
    return text[:max_length]
