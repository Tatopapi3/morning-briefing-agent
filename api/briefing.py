import hmac
import os
import sys
from http.server import BaseHTTPRequestHandler

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from agent import run  # noqa: E402


def check_auth(expected, header):
    """HTTP status for a request: 200 to proceed, 401 wrong/missing token, 503 not configured.

    Fails CLOSED: with no CRON_SECRET set, nobody gets in. This endpoint reads
    Gmail, Calendar and Slack and returns a summary, so "no secret configured"
    must never mean "open to everyone" (it used to).
    """
    if not expected:
        return 503
    if not hmac.compare_digest(header.encode(), f"Bearer {expected}".encode()):
        return 401
    return 200


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        status = check_auth(os.environ.get("CRON_SECRET"), self.headers.get("Authorization", ""))
        if status != 200:
            self.send_response(status)
            self.end_headers()
            self.wfile.write(b"Unauthorized" if status == 401 else b"Endpoint not configured")
            return

        try:
            briefing = run()
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(briefing.encode("utf-8"))
        except Exception as e:
            self.send_response(500)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(f"Briefing failed: {e}".encode("utf-8"))
