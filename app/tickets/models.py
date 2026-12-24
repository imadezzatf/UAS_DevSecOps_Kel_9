from django.conf import settings
from django.db import models

class Ticket(models.Model):
    class Status(models.TextChoices):
        OPEN = "open", "Baru"
        PROGRESS = "progress", "Diproses"
        DONE = "done", "Selesai"

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    title = models.CharField(max_length=150)
    description = models.TextField(max_length=2000)
    category = models.CharField(max_length=20, choices=[(c, c) for c in ("akademik", "jaringan", "fasilitas", "keuangan")])
    priority = models.CharField(max_length=10, default="sedang", choices=[(c, c) for c in ("rendah", "sedang", "tinggi")])
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.OPEN)
    created_at = models.DateTimeField(auto_now_add=True)

class Comment(models.Model):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name="comments")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    body = models.TextField(max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)
