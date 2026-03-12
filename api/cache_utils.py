from django.core.cache import cache

# Cache timeout constants (in seconds)
PATIENT_LIST_TIMEOUT = 120    # 2 minutes
PATIENT_DETAIL_TIMEOUT = 300  # 5 minutes
DOCTOR_LIST_TIMEOUT = 120     # 2 minutes
DOCTOR_DETAIL_TIMEOUT = 300   # 5 minutes
APPOINTMENT_LIST_TIMEOUT = 60  # 1 minute
APPOINTMENT_DETAIL_TIMEOUT = 180  # 3 minutes

# Cache key helpers
def patient_list_key():
    return "patients:list"

def patient_detail_key(pk):
    return f"patients:detail:{pk}"

def doctor_list_key():
    return "doctors:list"

def doctor_detail_key(pk):
    return f"doctors:detail:{pk}"

def appointment_list_key():
    return "appointments:list"

def appointment_detail_key(pk):
    return f"appointments:detail:{pk}"


def invalidate_patient_cache(pk=None):
    """Clear patient list cache and optionally a specific patient detail cache."""
    cache.delete(patient_list_key())
    if pk:
        cache.delete(patient_detail_key(pk))


def invalidate_doctor_cache(pk=None):
    """Clear doctor list cache and optionally a specific doctor detail cache."""
    cache.delete(doctor_list_key())
    if pk:
        cache.delete(doctor_detail_key(pk))


def invalidate_appointment_cache(pk=None):
    """Clear appointment list cache and optionally a specific appointment detail cache."""
    cache.delete(appointment_list_key())
    if pk:
        cache.delete(appointment_detail_key(pk))
