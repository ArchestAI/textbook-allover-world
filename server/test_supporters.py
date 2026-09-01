import sqlite3
import unittest

import oneearth_server as app


class SupportersTests(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.conn.executescript(app.SCHEMA)
        stamp = app.iso(app.now())
        for uid, email, role in ((1, "a@example.org", "donor"), (2, "b@example.org", "donor"),
                                 (3, "c@example.org", "member"), (4, "d@example.org", "admin")):
            self.conn.execute(
                "INSERT INTO users (id, email, name, pw_hash, salt, role, created, donor_since) VALUES (?,?,?,?,?,?,?,?)",
                (uid, email, "User %d" % uid, b"h", b"s", role, stamp, stamp if role == "donor" else None))

    def tearDown(self):
        self.conn.close()

    def test_nobody_is_listed_until_they_have_chosen(self):
        p = app.supporters_payload(self.conn)
        self.assertEqual((p["count"], p["anonymous"], p["supporters"]), (2, 2, []))

    def test_a_choice_lists_by_the_chosen_name_with_a_tidied_note(self):
        self.assertIsNone(app.set_thanks(self.conn, 1, {"kind": "classroom", "name": "  Class 3B ", "note": "for  our\n students "}))
        p = app.supporters_payload(self.conn)
        self.assertEqual(len(p["supporters"]), 1)
        s = p["supporters"][0]
        self.assertEqual((s["name"], s["kind"], s["note"], len(s["since"])), ("Class 3B", "classroom", "for our students", 10))
        self.assertEqual(p["anonymous"], 1)
        self.assertEqual(self.conn.execute("SELECT name FROM users WHERE id = 1").fetchone()[0], "Class 3B")

    def test_anonymous_is_counted_not_named(self):
        self.assertIsNone(app.set_thanks(self.conn, 1, {"kind": "anonymous"}))
        p = app.supporters_payload(self.conn)
        self.assertEqual((p["supporters"], p["anonymous"]), ([], 2))

    def test_validation(self):
        self.assertIsNotNone(app.set_thanks(self.conn, 1, {"kind": "banner"}))
        self.conn.execute("UPDATE users SET name = '' WHERE id = 1")
        self.assertIsNotNone(app.set_thanks(self.conn, 1, {"kind": "name", "name": "   "}))
        self.assertIsNone(app.set_thanks(self.conn, 2, {"kind": "name"}))   # no name sent: the account's own name stands
        self.assertEqual(app.supporters_payload(self.conn)["supporters"][0]["name"], "User 2")

    def test_only_confirmed_supporters_appear(self):
        app.set_thanks(self.conn, 3, {"kind": "name", "name": "Member"})       # a member may pre-set…
        app.set_thanks(self.conn, 4, {"kind": "name", "name": "Admin"})        # …an admin without a payment too
        self.assertEqual(app.supporters_payload(self.conn)["supporters"], [])
        self.conn.execute("UPDATE users SET role = 'donor' WHERE id = 3")
        self.conn.execute("INSERT INTO stripe_events (event_id, event_type, received) VALUES ('evt', 'checkout.session.completed', ?)", (app.iso(app.now()),))
        self.conn.execute("INSERT INTO support_checkout_refs (reference, user_id, kind, created) VALUES ('ref', 4, 'once', ?)", (app.iso(app.now()),))
        self.conn.execute("INSERT INTO support_payments (event_id, user_id, reference, kind, stripe_session_id, paid_at) VALUES ('evt', 4, 'ref', 'once', 'cs', ?)", (app.iso(app.now()),))
        self.assertEqual([s["name"] for s in app.supporters_payload(self.conn)["supporters"]], ["Member", "Admin"])

    def test_migration_adds_the_columns_to_an_older_database(self):
        old = sqlite3.connect(":memory:")
        old.executescript(app.SCHEMA.replace(
            "  donor_note TEXT NOT NULL DEFAULT '',\n  thanks_kind TEXT NOT NULL DEFAULT 'name',\n  thanks_note TEXT NOT NULL DEFAULT '',\n  thanks_set TEXT\n", "  donor_note TEXT NOT NULL DEFAULT ''\n"))
        self.assertNotIn("thanks_kind", [r[1] for r in old.execute("PRAGMA table_info(users)")])
        for table, column, decl in app.MIGRATIONS:
            have = [r[1] for r in old.execute("PRAGMA table_info(%s)" % table)]
            if column not in have:
                old.execute("ALTER TABLE %s ADD COLUMN %s %s" % (table, column, decl))
        self.assertEqual(old.execute("SELECT thanks_kind FROM users").fetchall(), [])
        old.close()


if __name__ == "__main__":
    unittest.main()
