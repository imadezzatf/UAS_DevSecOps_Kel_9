from types import SimpleNamespace
from django.test import SimpleTestCase
from rest_framework.serializers import ValidationError
from tickets.models import Ticket
from tickets.views import TicketSerializer, UserSerializer

def serializer_untuk(is_staff):
    request = SimpleNamespace(user=SimpleNamespace(is_staff=is_staff))
    return TicketSerializer(context={"request": request})

class UnitTest(SimpleTestCase):
    def test_nilai_awal_tiket(self):
        t = Ticket()
        self.assertEqual((t.status, t.priority), ("open", "sedang"))

    def test_admin_boleh_ubah_status(self):
        self.assertEqual(serializer_untuk(True).validate_status("done"), "done")

    def test_mahasiswa_ditolak_ubah_status(self):
        with self.assertRaises(ValidationError):
            serializer_untuk(False).validate_status("done")

    def test_password_pendek_ditolak(self):
        with self.assertRaises(Exception):
            UserSerializer().validate_password("123")
