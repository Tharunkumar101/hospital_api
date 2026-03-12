from django.db import models
from django.conf import settings
from cryptography.fernet import Fernet
import base64


def get_fernet():
    """Return a Fernet instance using the configured encryption key."""
    key = settings.ENCRYPTION_KEY
    if not key:
        # Fallback: generate a key from SECRET_KEY (for dev only)
        import hashlib
        raw = hashlib.sha256(settings.SECRET_KEY.encode()).digest()
        key = base64.urlsafe_b64encode(raw)
    elif isinstance(key, str):
        key = key.encode()
    return Fernet(key)


def encrypt_phone(phone: str) -> str:
    """Encrypt a phone number string."""
    f = get_fernet()
    return f.encrypt(phone.encode()).decode()


def decrypt_phone(token: str) -> str:
    """Decrypt an encrypted phone number string."""
    f = get_fernet()
    return f.decrypt(token.encode()).decode()


class Patient(models.Model):
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    ]

    name = models.CharField(max_length=255)
    _phone_number = models.TextField(db_column='phone_number')  # stored encrypted
    age = models.PositiveIntegerField()
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'patients'
        ordering = ['-created_at']

    @property
    def phone_number(self):
        try:
            return decrypt_phone(self._phone_number)
        except Exception:
            return self._phone_number  # return as-is if not encrypted

    @phone_number.setter
    def phone_number(self, value):
        self._phone_number = encrypt_phone(value)

    def __str__(self):
        return f"{self.name} (Patient #{self.id})"


class Doctor(models.Model):
    name = models.CharField(max_length=255)
    specialty = models.CharField(max_length=255)
    phone_number = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'doctors'
        ordering = ['-created_at']

    def __str__(self):
        return f"Dr. {self.name} ({self.specialty})"


class Appointment(models.Model):
    STATUS_CHOICES = [
        ('SCHEDULED', 'Scheduled'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    ]

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='appointments')
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='appointments')
    date_time = models.DateTimeField()
    notes = models.TextField(blank=True, default='')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='SCHEDULED')
    location = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'appointments'
        ordering = ['-date_time']

    def __str__(self):
        return f"Appointment #{self.id} - {self.patient.name} with Dr. {self.doctor.name}"
