"""Network connectivity utilities."""

from __future__ import annotations

import socket


def check_connectivity(host: str = "8.8.8.8", port: int = 443, timeout: float = 3.0) -> bool:
    """Simple TCP connectivity check."""
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        s.close()
        return True
    except OSError:
        return False


def check_http_endpoint(url: str, timeout: float = 5.0) -> bool:
    """Check if an HTTP endpoint is reachable (HEAD request)."""
    import urllib.request

    try:
        req = urllib.request.Request(url, method="HEAD")
        urllib.request.urlopen(req, timeout=timeout)
        return True
    except Exception:
        return False
