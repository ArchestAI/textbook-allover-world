import hashlib
import hmac
import json
import sqlite3
import time
import unittest

import oneearth_server as app


class StripeSupportTests(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.conn.executescript(app.SCHEMA)
        self.conn.execute(
            "INSERT INTO users (id, email, name, pw_hash, salt, role, created) "
            "VALUES (1, 'reader@example.org', 'Reader', ?, ?, 'member', ?)",
            (b"hash", b"salt", app.iso(app.now())),
        )

    def tearDown(self):
        self.conn.close()

    def add_reference(self, reference="oe_test", kind="once"):
        self.conn.execute(
            "INSERT INTO support_checkout_refs (reference, user_id, kind, created) VALUES (?,?,?,?)",
            (reference, 1, kind, app.iso(app.now())),
        )

    def event(self, event_id="evt_1", reference="oe_test", mode="payment", payment_status="paid"):
        return {
            "id": event_id,
            "type": "checkout.session.completed",
            "data": {"object": {
                "id": "cs_" + event_id,
                "client_reference_id": reference,
                "mode": mode,
                "payment_status": payment_status,
                "amount_total": 500,
                "currency": "usd",
            }},
        }

    def test_signature_verification_and_replay_window(self):
        raw = json.dumps({"id": "evt_sig"}).encode()
        secret = "whsec_test"
        timestamp = int(time.time())
        signature = hmac.new(
            secret.encode(), str(timestamp).encode() + b"." + raw, hashlib.sha256
        ).hexdigest()
        header = "t=%s,v1=bad,v1=%s" % (timestamp, signature)
        self.assertTrue(app.stripe_signature_ok(raw, header, secret, at=timestamp))
        self.assertFalse(app.stripe_signature_ok(raw, header, secret, at=timestamp + 301))
        self.assertFalse(app.stripe_signature_ok(raw + b" ", header, secret, at=timestamp))

    def test_paid_checkout_upgrades_member_once(self):
        self.add_reference()
        result = app.apply_stripe_event(self.conn, self.event())
        self.assertTrue(result["supporter"])
        user = self.conn.execute("SELECT * FROM users WHERE id = 1").fetchone()
        self.assertEqual(user["role"], "donor")
        self.assertIsNotNone(user["donor_since"])
        self.assertIn("Stripe one-time", user["donor_note"])
        self.assertEqual(self.conn.execute("SELECT COUNT(*) FROM support_payments").fetchone()[0], 1)

        duplicate = app.apply_stripe_event(self.conn, self.event())
        self.assertTrue(duplicate["duplicate"])
        self.assertEqual(self.conn.execute("SELECT COUNT(*) FROM support_payments").fetchone()[0], 1)

    def test_unpaid_completion_waits_for_async_success(self):
        self.add_reference()
        waiting = app.apply_stripe_event(
            self.conn, self.event(event_id="evt_wait", payment_status="unpaid")
        )
        self.assertTrue(waiting["awaiting_payment"])
        self.assertEqual(self.conn.execute("SELECT role FROM users WHERE id = 1").fetchone()[0], "member")

        paid = self.event(event_id="evt_paid")
        paid["type"] = "checkout.session.async_payment_succeeded"
        result = app.apply_stripe_event(self.conn, paid)
        self.assertTrue(result["supporter"])
        self.assertEqual(self.conn.execute("SELECT role FROM users WHERE id = 1").fetchone()[0], "donor")

    def test_monthly_reference_requires_subscription_mode(self):
        self.add_reference(kind="monthly")
        result = app.apply_stripe_event(self.conn, self.event())
        self.assertTrue(result["mode_mismatch"])
        self.assertEqual(self.conn.execute("SELECT role FROM users WHERE id = 1").fetchone()[0], "member")


if __name__ == "__main__":
    unittest.main()
