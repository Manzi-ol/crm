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
        self.c.post(
            "/t/interactions/new",
            data={"contact_id": "1", "kind": "call", "note": "Discussed pilot", "date": "2026-12-01"},
        )
        r = self.c.get("/contacts/1")
        self.assertIn(b"Discussed pilot", r.data)

    def test_invalid_stage_rejected(self):
        self.c.post("/deals/1/stage", data={"stage": "nope"})
        self.assertIn(b"Unknown stage", self.c.get("/pipeline").data)

    def test_move_deal_to_lost_updates_pipeline(self):
        self.c.post("/deals/2/stage", data={"stage": "lost"})
        page = self.c.get("/pipeline").data
        self.assertIn(b"Lost", page)
        self.assertIn(b"800,000.00", page)
        self.assertIn(b"1,500,000.00", page)

    def test_contact_page_shows_details_and_404_for_missing(self):
        page = self.c.get("/contacts/1").data
        self.assertIn(b"Aline Uwase", page)
        self.assertIn(b"Soma Ltd", page)
        self.assertIn(b"aline@soma.rw", page)
        missing = self.c.get("/contacts/999")
        self.assertEqual(missing.status_code, 404)
        self.assertIn(b"Contact not found", missing.data)

    def test_move_missing_deal_returns_404(self):
        response = self.c.post("/deals/999/stage", data={"stage": "won"})
        self.assertEqual(response.status_code, 404)
        self.assertIn(b"Deal not found", response.data)

    def test_pipeline_lists_deals_and_contacts(self):
        page = self.c.get("/pipeline").data
        self.assertIn(b"Pilot rollout", page)
        self.assertIn(b"Aline Uwase", page)
        self.assertIn(b"Annual support", page)
