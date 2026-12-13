import os
import sys
import types
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "api"))
# api/briefing.py imports agent (Google/Slack clients); the auth check is a
# pure function, so stub that import for the test.
sys.modules.setdefault("agent", types.SimpleNamespace(run=lambda: "stub"))

from briefing import check_auth  # noqa: E402


class CheckAuth(unittest.TestCase):
    def test_fails_closed_when_no_secret_is_configured(self):
        self.assertEqual(check_auth(None, ""), 503)
        self.assertEqual(check_auth("", "Bearer "), 503)
        self.assertEqual(check_auth(None, "Bearer anything"), 503)

    def test_rejects_missing_or_wrong_token(self):
        self.assertEqual(check_auth("s3cret", ""), 401)
        self.assertEqual(check_auth("s3cret", "Bearer wrong"), 401)
        self.assertEqual(check_auth("s3cret", "s3cret"), 401)

    def test_accepts_the_right_token(self):
        self.assertEqual(check_auth("s3cret", "Bearer s3cret"), 200)


if __name__ == "__main__":
    unittest.main()
