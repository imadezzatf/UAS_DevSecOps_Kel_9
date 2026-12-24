from django.contrib.auth.models import User
from django.core.cache import cache
from rest_framework.test import APITestCase

PW = "Uji-coba-" + "kuat-123"
DATA = {"title": "Wifi mati", "description": "Lantai 2", "category": "jaringan"}

class ApiTest(APITestCase):
    def setUp(self):
        cache.clear()
        self.ani = User.objects.create_user("ani", password=PW)
        self.budi = User.objects.create_user("budi", password=PW)
        self.admin = User.objects.create_user("admin", password=PW, is_staff=True)

    def buat(self):
        self.client.force_authenticate(self.ani)
        return f"/api/tickets/{self.client.post('/api/tickets/', DATA).json()['id']}/"

    def test_register_dan_login(self):
        data = {"username": "cici", "password": PW}
        self.assertEqual(self.client.post("/api/register", data).status_code, 201)
        self.assertIn("access", self.client.post("/api/login", data).json())

    def test_butuh_login(self):
        self.assertEqual(self.client.get("/api/tickets/").status_code, 401)

    def test_tiket_user_lain_tersembunyi(self):
        url = self.buat()
        self.client.force_authenticate(self.budi)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.post(url + "comment/", {"body": "x"}).status_code, 404)

    def test_hanya_admin_ubah_status(self):
        url = self.buat()
        self.assertEqual(self.client.patch(url, {"status": "done"}).status_code, 400)
        self.client.force_authenticate(self.admin)
        self.assertEqual(self.client.patch(url, {"status": "done"}).status_code, 200)
        self.assertEqual(self.client.get("/api/stats").json()["done"], 1)

    def test_komentar_dan_cari(self):
        url = self.buat()
        self.assertEqual(self.client.post(url + "comment/", {"body": "Tolong"}).status_code, 201)
        self.assertEqual(len(self.client.get("/api/tickets/?q=wifi&status=open").json()), 1)
        self.assertEqual(self.client.get("/api/me").json()["username"], "ani")

    def test_halaman(self):
        self.assertEqual(self.client.get("/health").status_code, 200)
        r = self.client.get("/")
        self.assertEqual(r.status_code, 200)
        r.close()
