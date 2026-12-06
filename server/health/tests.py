from unittest import mock

from django.db import OperationalError, connection
from django.test import SimpleTestCase, TestCase


class HealthTests(TestCase):
    def test_ok(self):
        response = self.client.get("/health/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_only_get(self):
        self.assertEqual(self.client.post("/health/").status_code, 405)

    def test_database_down(self):
        with mock.patch.object(
            connection, "cursor", side_effect=OperationalError("boom /secret/path")
        ):
            with self.assertLogs("health.views", level="ERROR") as logs:
                response = self.client.get("/health/")
        self.assertEqual(response.status_code, 503)
        self.assertIn("boom /secret/path", logs.output[0])
        self.assertEqual(response.json(), {"status": "error"})
        self.assertNotIn("secret", response.content.decode())


class SqlitePragmaTests(TestCase):
    def pragma(self, name):
        with connection.cursor() as cursor:
            cursor.execute(f"PRAGMA {name}")
            return cursor.fetchone()[0]

    def test_wal_enabled(self):
        self.assertEqual(self.pragma("journal_mode"), "wal")

    def test_busy_timeout(self):
        self.assertGreaterEqual(self.pragma("busy_timeout"), 5000)

    def test_synchronous_normal(self):
        self.assertEqual(self.pragma("synchronous"), 1)


class AdminTests(SimpleTestCase):
    def test_admin_login_page(self):
        self.assertEqual(self.client.get("/admin/login/").status_code, 200)
