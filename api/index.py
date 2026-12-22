"""Vercel Python serverless entrypoint delegating API requests to ElysiaHandler."""

import os
import sys
import urllib.parse
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

# Enforce production/proxy-safe defaults before importing main
os.environ.setdefault("HOST", "0.0.0.0")
os.environ.setdefault("ELYSIA_ALLOW_SERVER_EXEC", "0")
os.environ.setdefault("ELYSIA_TRUST_PROXY", "1")

from main import ElysiaHandler


class handler(ElysiaHandler):
    """Handle API, auth, and health requests on Vercel serverless runtime."""

    def _restore_rewritten_path(self):
        """Restore the original API path and query parameters stripped by Vercel rewrites."""
        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qsl(parsed.query, keep_blank_values=True)
        original_path = None
        remaining = []
        for key, val in params:
            if key == "__path" and original_path is None:
                original_path = val
            else:
                remaining.append((key, val))

        if not original_path:
            return

        if not original_path.startswith("/"):
            original_path = "/" + original_path
        clean_query = urllib.parse.urlencode(remaining)
        self.path = f"{original_path}?{clean_query}" if clean_query else original_path

    def do_GET(self):
        self._restore_rewritten_path()
        return super().do_GET()

    def do_POST(self):
        self._restore_rewritten_path()
        return super().do_POST()

    def do_HEAD(self):
        self._restore_rewritten_path()
        return super().do_HEAD()
