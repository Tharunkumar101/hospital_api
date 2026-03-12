from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import Patient, Doctor, Appointment


# ─── JWT Custom Claims ────────────────────────────────────────────────────────

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Adds a custom 'role' claim to the JWT payload."""

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        # Add custom claims
        token['role'] = 'admin' if user.is_staff else 'user'
        token['username'] = user.username
        token['email'] = user.email
        return token


# ─── Patient ──────────────────────────────────────────────────────────────────

class PatientSerializer(serializers.ModelSerializer):
    phone_number = serializers.CharField(write_only=False)

    class Meta:
        model = Patient
        fields = ['id', 'name', 'phone_number', 'age', 'gender', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']

    def to_representation(self, instance):
        """Show decrypted phone number in responses."""
        rep = super().to_representation(instance)
        rep['phone_number'] = instance.phone_number  # decrypted via property
        return rep

    def create(self, validated_data):
        phone = validated_data.pop('phone_number')
        patient = Patient(**validated_data)
        patient.phone_number = phone  # uses the setter (encrypts)
        patient.save()
        return patient

    def update(self, instance, validated_data):
        if 'phone_number' in validated_data:
            phone = validated_data.pop('phone_number')
            instance.phone_number = phone  # encrypts via setter
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance


# ─── Doctor ───────────────────────────────────────────────────────────────────

class DoctorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Doctor
        fields = ['id', 'name', 'specialty', 'phone_number', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


# ─── Appointment ──────────────────────────────────────────────────────────────

class AppointmentSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source='patient.name', read_only=True)
    doctor_name = serializers.CharField(source='doctor.name', read_only=True)

    class Meta:
        model = Appointment
        fields = [
            'id', 'patient', 'patient_name', 'doctor', 'doctor_name',
            'date_time', 'notes', 'status', 'location',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'patient_name', 'doctor_name', 'created_at', 'updated_at']

    def validate_status(self, value):
        allowed = ['SCHEDULED', 'COMPLETED', 'CANCELLED']
        if value not in allowed:
            raise serializers.ValidationError(f"Status must be one of: {allowed}")
        return value
