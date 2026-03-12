from django.contrib import admin
from .models import Patient, Doctor, Appointment


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'age', 'gender', 'created_at']
    search_fields = ['name']
    list_filter = ['gender']


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'specialty', 'phone_number', 'created_at']
    search_fields = ['name', 'specialty']


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['id', 'patient', 'doctor', 'date_time', 'status', 'location']
    list_filter = ['status']
    search_fields = ['patient__name', 'doctor__name']
