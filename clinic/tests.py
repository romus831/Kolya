from django.test import Client, TestCase


class ClinicSmokeTests(TestCase):
    def test_index_ok(self):
        r = Client().get('/')
        self.assertEqual(r.status_code, 200)
