from django.db import models
import uuid

class QRSession(models.Model):
    id = models.UUIDField(primary_key=True, default = uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)


class Submission(models.Model):
    qr_session = models.ForeignKey(QRSession, on_delete=models.CASCADE, related_name = 'submissions')
    name = models.CharField(max_length=100)
    contact = models.CharField(max_length=20)
    submitted_at = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return f"{self.name} ({self.contact})"
