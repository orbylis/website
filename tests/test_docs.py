"""Addresses that moved, such as the developer documentation now on docs.orbylis.org."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build  # noqa: E402


class Redirects(unittest.TestCase):
    def test_a_moved_page_sends_the_reader_on_and_keeps_the_anchor(self):
        with tempfile.TemporaryDirectory() as temp:
            target = "https://docs.orbylis.org/hig/"
            build.redirect_stub(Path(temp), "/developers/hig/", target, "https://orbylis.org")
            page = (Path(temp) / "developers/hig/index.html").read_text()
        self.assertIn(f'location.replace("{target}" + location.hash)', page)
        self.assertIn(f'<link rel="canonical" href="{target}">', page)
