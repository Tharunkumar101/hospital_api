# Hospital API

A Django REST Framework service for managing patients, doctors, and appointments — with PostgreSQL, Redis caching, and JWT authentication.

---

## Tech Stack

- **Django 4.2** + **Django REST Framework**
- **PostgreSQL** — primary database
- **Redis** — response caching
- **Simple JWT** — JWT auth with custom claims + token blacklisting
- **Cryptography (Fernet)** — phone number encryption at rest

---

## Setup Instructions

### 1. Clone & Install Dependencies

```bash
git clone <your-repo-url>
cd hospital_api

python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

### 2. PostgreSQL Setup

```bash
# Start PostgreSQL and create the database
psql -U postgres
CREATE DATABASE hospital_db;
\q
```

### 3. Redis Setup

```bash
# macOS
brew install redis && brew services start redis

# Ubuntu/Debian
sudo apt install redis-server && sudo systemctl start redis

# Verify Redis is running
redis-cli ping    # Should return: PONG
```

### 4. Environment Variables

```bash
cp .env.example .env
```

Edit `.env` with your values:

```env
SECRET_KEY=your-django-secret-key-here
DEBUG=True
DB_NAME=hospital_db
DB_USER=postgres
DB_PASSWORD=your_db_password
DB_HOST=localhost
DB_PORT=5432
REDIS_URL=redis://127.0.0.1:6379/1
ENCRYPTION_KEY=your-fernet-key-here
```

**Generate an encryption key for phone numbers:**

```python
from cryptography.fernet import Fernet
print(Fernet.generate_key().decode())
# Copy the output into ENCRYPTION_KEY in .env
```

### 5. Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Create a Superuser (for Admin & JWT login)

```bash
python manage.py createsuperuser
```

### 7. Start the Server

```bash
python manage.py runserver
```

API is available at: `http://localhost:8000/`

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/token/` | Get access + refresh tokens |
| POST | `/api/token/refresh/` | Refresh access token |
| POST | `/api/token/decode/` | Decode a JWT payload |
| GET/POST | `/api/patients/` | List all / Create patient |
| GET/PUT/PATCH/DELETE | `/api/patients/<id>/` | Patient detail |
| GET/POST | `/api/doctors/` | List all / Create doctor |
| GET/PUT/PATCH/DELETE | `/api/doctors/<id>/` | Doctor detail |
| GET/POST | `/api/appointments/` | List all / Create appointment |
| GET/PUT/PATCH/DELETE | `/api/appointments/<id>/` | Appointment detail |

---

## curl Examples

### Get JWT Token

```bash
curl -X POST http://localhost:8000/api/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "yourpassword"}'
```

Response:
```json
{
  "access": "eyJ0eXAiOiJKV1Q...",
  "refresh": "eyJ0eXAiOiJKV1Q..."
}
```

Save the access token:
```bash
TOKEN="eyJ0eXAiOiJKV1Q..."
```

---

### Decode a Token (no secret exposed)

```bash
curl -X POST http://localhost:8000/api/token/decode/ \
  -H "Content-Type: application/json" \
  -d '{"token": "'$TOKEN'"}'
```

Response:
```json
{
  "payload": {
    "token_type": "access",
    "exp": 1700000000,
    "iat": 1699998200,
    "user_id": 1,
    "role": "admin",
    "username": "admin",
    "email": "admin@example.com"
  }
}
```

---

### Create a Patient

```bash
curl -X POST http://localhost:8000/api/patients/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Tharun Kumar",
    "phone_number": "9876543210",
    "age": 28,
    "gender": "M"
  }'
```

---

### List Patients (demonstrates caching)

```bash
# First call — hits database
curl -X GET http://localhost:8000/api/patients/ \
  -H "Authorization: Bearer $TOKEN"
# Response includes: "source": "db"

# Second call within 2 minutes — served from Redis
curl -X GET http://localhost:8000/api/patients/ \
  -H "Authorization: Bearer $TOKEN"
# Response includes: "source": "cache"
```

---

### Create a Doctor

```bash
curl -X POST http://localhost:8000/api/doctors/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Priya Sharma",
    "specialty": "Cardiology",
    "phone_number": "9123456780"
  }'
```

---

### Create an Appointment

```bash
curl -X POST http://localhost:8000/api/appointments/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "patient": 1,
    "doctor": 1,
    "date_time": "2024-12-20T10:30:00Z",
    "notes": "Follow-up checkup",
    "status": "SCHEDULED",
    "location": "Room 204, Block B"
  }'
```

---

### Update Appointment Status

```bash
curl -X PATCH http://localhost:8000/api/appointments/1/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"status": "COMPLETED"}'
```

---

### Refresh Token

```bash
curl -X POST http://localhost:8000/api/token/refresh/ \
  -H "Content-Type: application/json" \
  -d '{"refresh": "<your-refresh-token>"}'
```

> Note: After refreshing, the old refresh token is blacklisted and cannot be reused (token rotation is enabled).

---

## Redis Caching Behavior

| Resource | List Cache | Detail Cache |
|----------|-----------|--------------|
| Patients | 2 minutes | 5 minutes |
| Doctors | 2 minutes | 5 minutes |
| Appointments | 1 minute | 3 minutes |

Cache is **automatically invalidated** on any create, update, or delete — so reads are always fresh after a write.

The `source` field in every list/detail response tells you whether data came from `"db"` or `"cache"`.

---

## Security Notes

- Patient phone numbers are **encrypted at rest** using Fernet symmetric encryption.
- JWT tokens include a custom `role` claim (`admin` or `user`).
- Refresh tokens are **rotated** on each use and **blacklisted** after rotation.
- The `/api/token/decode/` endpoint decodes without verifying the signature — safe to use on the frontend, never exposes the secret key.
