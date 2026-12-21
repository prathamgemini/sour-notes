import unittest
from api.index import app

class WebTests(unittest.TestCase):
    def setUp(self):
        self.client=app.test_client()

    def test_home(self):
        page=self.client.get('/')
        self.assertEqual(page.status_code,200)
        self.assertIn(b'Sour Notes',page.data)
        self.assertNotIn(b'/*BASE*/',page.data)

    def test_hosted_demos(self):
        self.assertEqual(self.client.get('/demo').location,'https://sour-notes.vercel.app/demo')
        self.assertEqual(self.client.get('/report/unknown').status_code,404)
