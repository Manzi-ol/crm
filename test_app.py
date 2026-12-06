import os
import tempfile
import unittest

from app import create


class AppCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.app = create(os.path.join(self.tmp, "test.db"))
        self.app.config.update(TESTING=True)
        self.c = self.app.test_client()

class CrmTests(AppCase):
    def test_pipeline_totals(self):
        html = self.c.get("/pipeline").data
        self.assertIn(b"2,300,000.00", html)
        self.assertIn(b"600,000.00", html)

    def test_move_deal_to_won(self):
        self.c.post("/deals/1/stage", data={"stage": "won"})
        self.assertIn(b"2,100,000.00", self.c.get("/pipeline").data)

    def test_contact_timeline(self):
        self.c.post("/t/interactions/new", data={"contact_id": "1", "kind": "call", "note": "Discussed pilot", "date": "2026-12-01"})
        r = self.c.get("/contacts/1")
        self.assertIn(b"Discussed pilot", r.data)

    def test_invalid_stage_rejected(self):
        self.c.post("/deals/1/stage", data={"stage": "nope"})
        self.assertIn(b"Unknown stage", self.c.get("/pipeline").data)
