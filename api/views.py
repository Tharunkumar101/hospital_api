from django.core.cache import cache
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.tokens import UntypedToken
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
import jwt
from django.conf import settings

from .models import Patient, Doctor, Appointment
from .serializers import (
    PatientSerializer, DoctorSerializer,
    AppointmentSerializer, CustomTokenObtainPairSerializer
)
from .cache_utils import (
    patient_list_key, patient_detail_key,
    doctor_list_key, doctor_detail_key,
    appointment_list_key, appointment_detail_key,
    PATIENT_LIST_TIMEOUT, PATIENT_DETAIL_TIMEOUT,
    DOCTOR_LIST_TIMEOUT, DOCTOR_DETAIL_TIMEOUT,
    APPOINTMENT_LIST_TIMEOUT, APPOINTMENT_DETAIL_TIMEOUT,
    invalidate_patient_cache, invalidate_doctor_cache, invalidate_appointment_cache
)


# ─── JWT Views ────────────────────────────────────────────────────────────────

class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer


class TokenDecodeView(APIView):
    """
    Decode a JWT token and return its payload.
    Does NOT expose the signing secret.
    POST /api/token/decode/  { "token": "<jwt_string>" }
    """
    permission_classes = [AllowAny]

    def post(self, request):
        token = request.data.get('token')
        if not token:
            return Response({'error': 'token field is required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Decode without verification to show payload (safe — no secret exposed)
            payload = jwt.decode(token, options={"verify_signature": False}, algorithms=["HS256"])
            # Remove sensitive internal fields
            payload.pop('jti', None)
            return Response({'payload': payload}, status=status.HTTP_200_OK)
        except jwt.DecodeError:
            return Response({'error': 'Invalid token format'}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


# ─── Patient Views ────────────────────────────────────────────────────────────

class PatientListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        cached = cache.get(patient_list_key())
        if cached is not None:
            return Response({'source': 'cache', 'data': cached})

        patients = Patient.objects.all()
        serializer = PatientSerializer(patients, many=True)
        cache.set(patient_list_key(), serializer.data, PATIENT_LIST_TIMEOUT)
        return Response({'source': 'db', 'data': serializer.data})

    def post(self, request):
        serializer = PatientSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            invalidate_patient_cache()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PatientDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, pk):
        try:
            return Patient.objects.get(pk=pk)
        except Patient.DoesNotExist:
            return None

    def get(self, request, pk):
        cached = cache.get(patient_detail_key(pk))
        if cached is not None:
            return Response({'source': 'cache', 'data': cached})

        patient = self.get_object(pk)
        if not patient:
            return Response({'error': 'Patient not found'}, status=status.HTTP_404_NOT_FOUND)

        serializer = PatientSerializer(patient)
        cache.set(patient_detail_key(pk), serializer.data, PATIENT_DETAIL_TIMEOUT)
        return Response({'source': 'db', 'data': serializer.data})

    def put(self, request, pk):
        patient = self.get_object(pk)
        if not patient:
            return Response({'error': 'Patient not found'}, status=status.HTTP_404_NOT_FOUND)

        serializer = PatientSerializer(patient, data=request.data)
        if serializer.is_valid():
            serializer.save()
            invalidate_patient_cache(pk)
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, pk):
        patient = self.get_object(pk)
        if not patient:
            return Response({'error': 'Patient not found'}, status=status.HTTP_404_NOT_FOUND)

        serializer = PatientSerializer(patient, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            invalidate_patient_cache(pk)
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        patient = self.get_object(pk)
        if not patient:
            return Response({'error': 'Patient not found'}, status=status.HTTP_404_NOT_FOUND)

        patient.delete()
        invalidate_patient_cache(pk)
        return Response(status=status.HTTP_204_NO_CONTENT)


# ─── Doctor Views ─────────────────────────────────────────────────────────────

class DoctorListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        cached = cache.get(doctor_list_key())
        if cached is not None:
            return Response({'source': 'cache', 'data': cached})

        doctors = Doctor.objects.all()
        serializer = DoctorSerializer(doctors, many=True)
        cache.set(doctor_list_key(), serializer.data, DOCTOR_LIST_TIMEOUT)
        return Response({'source': 'db', 'data': serializer.data})

    def post(self, request):
        serializer = DoctorSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            invalidate_doctor_cache()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DoctorDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, pk):
        try:
            return Doctor.objects.get(pk=pk)
        except Doctor.DoesNotExist:
            return None

    def get(self, request, pk):
        cached = cache.get(doctor_detail_key(pk))
        if cached is not None:
            return Response({'source': 'cache', 'data': cached})

        doctor = self.get_object(pk)
        if not doctor:
            return Response({'error': 'Doctor not found'}, status=status.HTTP_404_NOT_FOUND)

        serializer = DoctorSerializer(doctor)
        cache.set(doctor_detail_key(pk), serializer.data, DOCTOR_DETAIL_TIMEOUT)
        return Response({'source': 'db', 'data': serializer.data})

    def put(self, request, pk):
        doctor = self.get_object(pk)
        if not doctor:
            return Response({'error': 'Doctor not found'}, status=status.HTTP_404_NOT_FOUND)

        serializer = DoctorSerializer(doctor, data=request.data)
        if serializer.is_valid():
            serializer.save()
            invalidate_doctor_cache(pk)
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, pk):
        doctor = self.get_object(pk)
        if not doctor:
            return Response({'error': 'Doctor not found'}, status=status.HTTP_404_NOT_FOUND)

        serializer = DoctorSerializer(doctor, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            invalidate_doctor_cache(pk)
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        doctor = self.get_object(pk)
        if not doctor:
            return Response({'error': 'Doctor not found'}, status=status.HTTP_404_NOT_FOUND)

        doctor.delete()
        invalidate_doctor_cache(pk)
        return Response(status=status.HTTP_204_NO_CONTENT)


# ─── Appointment Views ────────────────────────────────────────────────────────

class AppointmentListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        cached = cache.get(appointment_list_key())
        if cached is not None:
            return Response({'source': 'cache', 'data': cached})

        appointments = Appointment.objects.select_related('patient', 'doctor').all()
        serializer = AppointmentSerializer(appointments, many=True)
        cache.set(appointment_list_key(), serializer.data, APPOINTMENT_LIST_TIMEOUT)
        return Response({'source': 'db', 'data': serializer.data})

    def post(self, request):
        serializer = AppointmentSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            invalidate_appointment_cache()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class AppointmentDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, pk):
        try:
            return Appointment.objects.select_related('patient', 'doctor').get(pk=pk)
        except Appointment.DoesNotExist:
            return None

    def get(self, request, pk):
        cached = cache.get(appointment_detail_key(pk))
        if cached is not None:
            return Response({'source': 'cache', 'data': cached})

        appointment = self.get_object(pk)
        if not appointment:
            return Response({'error': 'Appointment not found'}, status=status.HTTP_404_NOT_FOUND)

        serializer = AppointmentSerializer(appointment)
        cache.set(appointment_detail_key(pk), serializer.data, APPOINTMENT_DETAIL_TIMEOUT)
        return Response({'source': 'db', 'data': serializer.data})

    def put(self, request, pk):
        appointment = self.get_object(pk)
        if not appointment:
            return Response({'error': 'Appointment not found'}, status=status.HTTP_404_NOT_FOUND)

        serializer = AppointmentSerializer(appointment, data=request.data)
        if serializer.is_valid():
            serializer.save()
            invalidate_appointment_cache(pk)
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, pk):
        appointment = self.get_object(pk)
        if not appointment:
            return Response({'error': 'Appointment not found'}, status=status.HTTP_404_NOT_FOUND)

        serializer = AppointmentSerializer(appointment, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            invalidate_appointment_cache(pk)
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        appointment = self.get_object(pk)
        if not appointment:
            return Response({'error': 'Appointment not found'}, status=status.HTTP_404_NOT_FOUND)

        appointment.delete()
        invalidate_appointment_cache(pk)
        return Response(status=status.HTTP_204_NO_CONTENT)
