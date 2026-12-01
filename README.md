# 🏥 Healthcare Backend API

A production-ready RESTful API backend for healthcare management built with Django REST Framework, featuring JWT authentication, comprehensive API documentation, and robust patient-doctor relationship management.


## 📋 Table of Contents

- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Quick Start](#-quick-start)
- [API Documentation](#-api-documentation)
- [Project Structure](#-project-structure)
- [Testing](#-testing)
- [Deployment](#-deployment)
- [Environment Variables](#-environment-variables)
- [API Endpoints](#-api-endpoints)
- [Screenshots](#-screenshots)
- [Contributing](#-contributing)
- [License](#-license)

---

## ✨ Features

### Core Functionality
- 🔐 **JWT Authentication** - Secure token-based authentication with SimpleJWT
- 👤 **User Management** - Registration, login, and profile management
- 🏥 **Patient Management** - Complete CRUD operations with user-specific filtering
- 👨‍⚕️ **Doctor Management** - Full doctor profile management
- 🔗 **Patient-Doctor Mapping** - Relationship management with validation
- ✅ **Input Validation** - Comprehensive data validation and error handling
- 🔒 **Security** - Environment-based configuration, CORS, and permission controls

### Professional Features
- 📚 **Swagger/OpenAPI Docs** - Interactive API documentation at `/api/docs/`
- 📊 **Django Admin Panel** - Full-featured admin interface for data management
- 📝 **Logging System** - Rotating logs with configurable levels
- 🧪 **Automated Testing** - Complete test suite with 20+ API calls
- 📮 **Postman Collection** - Pre-configured collection with 15 endpoints
- 🐳 **Docker Support** - Slim production image and Docker Compose for local Postgres
- 🚀 **Free-tier deploy** - Render free web service (Singapore, Docker) and Neon free Postgres
- ❤️‍🩹 **Health check** - `GET /health` reports process and database status

---

## 🛠️ Tech Stack

| Technology | Purpose |
|------------|---------|
| **Django 5.0.1** | Web framework |
| **Django REST Framework 3.14.0** | API development |
| **PostgreSQL 15** | Local database (Docker Compose) or Neon in production |
| **SQLite** | Zero-setup local database and the Django test suite |
| **SimpleJWT 5.3.1** | JWT authentication |
| **drf-spectacular 0.29.0** | OpenAPI schema, Swagger UI, and ReDoc |
| **Docker** | Production image used by Render |
| **Gunicorn** | WSGI server, bound to `0.0.0.0:$PORT` |
| **WhiteNoise** | Static files for admin and the browsable API when `DEBUG=false` |

---

## 🚀 Quick Start

### Prerequisites

- Python 3.12 (3.11+ works locally)
- Git
- Docker and Docker Compose, only if you want local Postgres instead of SQLite

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/Anshul3977/healthcare-backend-api.git
   cd healthcare-backend-api
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv venv
   
   # On macOS/Linux:
   source venv/bin/activate
   
   # On Windows:
   venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Choose a database**

   **SQLite (no Docker).** Skip creating a `.env`, or leave `DATABASE_URL` and `DATABASE_NAME` empty. Django uses `db.sqlite3` in the project directory.

   **Local Postgres.** The example env matches `docker-compose.yml`:
   ```bash
   cp .env.example .env
   docker compose up -d
   ```

5. **Start Postgres only if you chose it**
   ```bash
   docker compose ps
   ```
   SQLite needs no extra process. The Compose file publishes Postgres on `localhost:5432`.

6. **Run migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

7. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

8. **Start development server**
   ```bash
   python manage.py runserver
   ```

9. **Access the application**
   - API Root: http://127.0.0.1:8000/api/
   - Health: http://127.0.0.1:8000/health
   - Swagger Docs: http://127.0.0.1:8000/api/docs/
   - ReDoc: http://127.0.0.1:8000/api/redoc/
   - Admin Panel: http://127.0.0.1:8000/admin/

---

## 📚 API Documentation

The API is fully documented using OpenAPI/Swagger specification.

### Access Documentation

- **Swagger UI**: http://127.0.0.1:8000/api/docs/
- **ReDoc**: http://127.0.0.1:8000/api/redoc/
- **OpenAPI Schema**: http://127.0.0.1:8000/api/schema/

### Interactive Testing

Use the Swagger UI to:
- Explore all available endpoints
- View request/response schemas
- Test endpoints directly in the browser
- Download the OpenAPI specification

---

## 📁 Project Structure

```
healthcare-backend-api/
│
├── healthcare_backend/          # Django project configuration
│   ├── settings.py             # Project settings
│   ├── urls.py                 # Main URL routing
│   ├── wsgi.py                 # WSGI configuration
│   └── asgi.py                 # ASGI configuration
│
├── core/                        # Main application
│   ├── models.py               # Database models (Patient, Doctor, Mapping)
│   ├── serializers.py          # DRF serializers with validation
│   ├── views.py                # API viewsets and logic
│   ├── urls.py                 # API endpoint routing
│   └── admin.py                # Django admin configuration
│
├── logs/                        # Local rotating logs (gitignored, off on Render)
├── manage.py                    # Django management script
├── requirements.txt             # Python dependencies
├── docker-compose.yml           # Local Postgres only
├── Dockerfile                   # Slim production image
├── entrypoint.sh                # migrate, then gunicorn on 0.0.0.0:$PORT
├── render.yaml                  # Render free Blueprint (Singapore, Docker)
├── .dockerignore
├── .env                         # Local secrets (not in git)
├── .env.example                 # Environment template
├── test_api.py                  # Live HTTP script (needs a running server)
├── Healthcare_API_Collection.json
├── DEPLOYMENT.md
└── README.md
```

---

## 🧪 Testing

### Django test suite

`python manage.py test` uses SQLite unless `DATABASE_URL` or `DATABASE_NAME` is set. `python-decouple` also reads a `.env` file in the project directory, so move that file aside when you want the SQLite suite and your `.env` points at Postgres.

```bash
python manage.py test
```

The suite covers `/health` (including a database outage, which still returns HTTP 200), Neon-style `DATABASE_URL` parsing (`sslmode=require`), the local SQLite and discrete Postgres configuration, and Swagger, ReDoc, and the OpenAPI schema with production settings (`DEBUG=false`, HTTPS behind a proxy).

### Live API script

With the server already running, this script registers a user and creates sample patients, doctors, and assignments:

```bash
python test_api.py
```

**Script coverage:**
- ✅ User registration
- ✅ User login (JWT)
- ✅ Create 5 patients
- ✅ Create 3 doctors
- ✅ Create 10 patient-doctor mappings
- ✅ List patients
- ✅ Get doctors for each patient

### Using Postman

1. Import `Healthcare_API_Collection.json` into Postman
2. The collection includes all 15 endpoints
3. JWT token is automatically saved after login
4. Test all CRUD operations interactively

### Manual Testing

Access the browsable API in your browser:
```
http://127.0.0.1:8000/api/
```

Login with admin credentials to test endpoints directly.

---

## 🚀 Deployment

The repository is set up for a zero-cost deploy: a **Render free** web service in **Singapore**, built with **Docker**, and a **Neon free** Postgres database you create yourself. Nothing in this repo is a live URL or a database password. Render assigns `https://<service-name>.onrender.com` only after you apply the Blueprint.

`render.yaml` declares:

| Setting | Value |
|---------|--------|
| Plan | `free` (0.1 CPU, 512 MB; spins down after 15 minutes without requests) |
| Region | `singapore` |
| Runtime | `docker` (the repo `Dockerfile`) |
| Health check | `GET /health` |
| `DATABASE_URL` | `sync: false` — paste the Neon string in the Dashboard |
| `SECRET_KEY` | `generateValue: true` — Render generates it |
| `DEBUG` | `False` |
| `ALLOWED_HOSTS` | `.onrender.com` (the app also trusts `RENDER_EXTERNAL_HOSTNAME`) |

Free web services have no SSH shell and no persistent disk. Migrations run from `entrypoint.sh` on every boot (`migrate`, then gunicorn on `0.0.0.0:${PORT:-8000}`). Create an admin user from your laptop against the same Neon URL; do not expect `render ssh` on the free plan.

### 1. Create a Neon database (free)

1. In the [Neon console](https://console.neon.tech), create a project on the Free plan.
2. Pick a region close to Render Singapore, such as AWS Asia Pacific (Singapore) / `ap-southeast-1`.
3. Copy the **direct** connection string. The hostname must **not** contain `-pooler`. Pooled connections go through PgBouncer in transaction mode, which breaks Django migrations and server-side cursors.
4. The string must include `sslmode=require`. Neon usually adds it. If it does not, append `?sslmode=require` (or `&sslmode=require` when a query string is already present). The app also forces `sslmode=require` for any `*.neon.tech` host.
5. Leave the string out of git. `.env` is gitignored.

Example shape (placeholders only):

```text
postgresql://USER:PASSWORD@ep-example.ap-southeast-1.aws.neon.tech/neondb?sslmode=require
```

Neon free compute suspends after a few minutes of idle time. The first query after that takes longer while the compute wakes. `/health` still returns HTTP 200 and sets `"database": "unavailable"` if the ping does not succeed within 3 seconds.

### 2. Apply the Render Blueprint

The Blueprint file has to be on the Git branch you connect. After this branch is merged, that branch is `main`.

1. Push the branch that contains `render.yaml` and `Dockerfile`.
2. Open Render's Blueprint create page for this repository: <https://dashboard.render.com/blueprint/new?repo=https://github.com/Anshul3977/healthcare-backend-api>
3. Choose the branch that contains `render.yaml`.
4. When Render prompts for `DATABASE_URL`, paste the Neon direct string. Do not commit it. `SECRET_KEY`, `DEBUG`, and `ALLOWED_HOSTS` are already set by the Blueprint.
5. Apply the Blueprint and wait until the service is live. The first boot runs migrations before gunicorn listens.

Then check, substituting the hostname Render shows in the Dashboard:

```bash
curl -sS "https://<your-service>.onrender.com/health"
curl -sS -o /dev/null -w "%{http_code}\n" "https://<your-service>.onrender.com/api/docs/"
curl -sS -o /dev/null -w "%{http_code}\n" "https://<your-service>.onrender.com/api/schema/"
```

`/health` returns JSON `{"status":"ok","database":"ok"}` when Postgres answers. Swagger UI is `/api/docs/`, ReDoc is `/api/redoc/`, and the schema is `/api/schema/`. Those pages are public when `DEBUG=false`. Swagger and ReDoc load their JavaScript from a CDN. The browsable API and Django admin use WhiteNoise and the static files collected in the image.

Create a superuser from your machine (free instances have no shell):

```bash
DATABASE_URL='postgresql://USER:PASSWORD@ep-example.ap-southeast-1.aws.neon.tech/neondb?sslmode=require' \
  python manage.py createsuperuser
```

API users can also self-register at `POST /api/auth/register/`.

### Free-tier limits worth knowing

- Render free web services spin down after 15 minutes without inbound traffic. The next request waits about a minute while the container starts, then the entrypoint migrates and boots gunicorn.
- Render free includes 750 instance hours per workspace per month. There is no shell, no persistent disk, and no scale-out. Local files, including SQLite, disappear on restart. Production data belongs in Neon.
- Neon free suspends the compute when it is idle and can suspend the project for the rest of the month if CU-hours or network transfer run out. Data is kept; connections fail until the quota resets or the plan is changed.
- Use the direct Neon URL in `DATABASE_URL`. A `-pooler` host is tolerated for short app queries (connections are not reused), but this service runs migrations on that same URL at startup.

### Other deployment notes

`DEPLOYMENT.md` still describes Heroku, EC2, and a longer Docker Compose layout. The image Render builds is the `Dockerfile` in the repository root, not a second Dockerfile from that guide.

**Local production-mode check** (SQLite, no Neon required):

```bash
SECRET_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(48))')" \
DEBUG=False \
ALLOWED_HOSTS=localhost,127.0.0.1 \
LOG_TO_FILE=false \
gunicorn healthcare_backend.wsgi:application --bind 0.0.0.0:8000
```

Do not set `DATABASE_URL` for that local check. The container entrypoint refuses to boot when `DEBUG` is false and both `DATABASE_URL` and `DATABASE_NAME` are missing, so an accidental Render deploy cannot fall back to an ephemeral SQLite file. A local Postgres `DATABASE_NAME` is still accepted.

---

## 🔐 Environment Variables

Create a `.env` file in the project root with the following variables:

```bash
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Set DATABASE_URL to override the discrete variables (Neon or any Postgres).
# DATABASE_URL=postgresql://USER:PASSWORD@ep-example.ap-southeast-1.aws.neon.tech/neondb?sslmode=require

DATABASE_NAME=healthcare_db
DATABASE_USER=healthcare_user
DATABASE_PASSWORD=healthcare_pass123
DATABASE_HOST=localhost
DATABASE_PORT=5432

# CORS_ALLOWED_ORIGINS=http://localhost:3000
```

| Variable | Local | Render |
|----------|--------|--------|
| `SECRET_KEY` | Any dev value while `DEBUG=true` | Generated by the Blueprint. Required when `DEBUG=false` |
| `DEBUG` | `True` | `False` |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1` (or `*` while debugging) | `.onrender.com` |
| `DATABASE_URL` | Unset, unless you point at Neon | Neon direct URL, `sslmode=require`, not committed |
| `DATABASE_NAME` / `USER` / `PASSWORD` / `HOST` / `PORT` | Docker Compose Postgres. Leave `DATABASE_NAME` empty for SQLite | Unset when `DATABASE_URL` is set |
| `CORS_ALLOWED_ORIGINS` | Optional comma-separated list. Unset allows every origin | Same |
| `LOG_TO_FILE` | `true` by default (writes `logs/django.log`) | `false` (logs go to stdout) |

**Security:** Never commit `.env` or a Neon URL. `.env.example` is the template. `change-me` and the built-in development `SECRET_KEY` are rejected when `DEBUG=false`.

---

## 📡 API Endpoints

### Authentication

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/auth/register/` | Register new user | ❌ |
| POST | `/api/auth/login/` | Login and get JWT tokens | ❌ |
| GET | `/health` | Process and database status (`200` JSON) | ❌ |

### Patients

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/patients/` | List all patients (user-specific) | ✅ |
| POST | `/api/patients/` | Create new patient | ✅ |
| GET | `/api/patients/{id}/` | Get patient details | ✅ |
| PUT | `/api/patients/{id}/` | Update patient | ✅ |
| DELETE | `/api/patients/{id}/` | Delete patient | ✅ |

### Doctors

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/doctors/` | List all doctors | ✅ |
| POST | `/api/doctors/` | Create new doctor | ✅ |
| GET | `/api/doctors/{id}/` | Get doctor details | ✅ |
| PUT | `/api/doctors/{id}/` | Update doctor | ✅ |
| DELETE | `/api/doctors/{id}/` | Delete doctor | ✅ |

### Patient-Doctor Mappings

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/mappings/` | List all mappings | ✅ |
| POST | `/api/mappings/` | Assign doctor to patient | ✅ |
| GET | `/api/mappings/patient/{id}/` | Get all doctors for a patient | ✅ |
| DELETE | `/api/mappings/{id}/` | Remove doctor assignment | ✅ |

### Example Requests

**Register User:**
```bash
curl -X POST http://127.0.0.1:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@example.com",
    "password": "SecurePass123!",
    "password2": "SecurePass123!"
  }'
```

**Login:**
```bash
curl -X POST http://127.0.0.1:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "SecurePass123!"
  }'
```

**Create Patient:**
```bash
curl -X POST http://127.0.0.1:8000/api/patients/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "first_name": "Jane",
    "last_name": "Smith",
    "date_of_birth": "1990-05-15",
    "gender": "F",
    "phone": "1234567890",
    "address": "123 Main St",
    "medical_history": "No known allergies"
  }'
```

---

## 📸 Screenshots

### Swagger API Documentation
![Swagger UI](docs/images/swagger-ui.png)

### Django Admin Panel
![Django Admin](docs/images/admin-panel.png)

### API Response Example
![API Response](docs/images/api-response.png)

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

### Development Guidelines

- Follow PEP 8 style guide for Python code
- Write meaningful commit messages
- Add tests for new features
- Update documentation as needed
- Ensure all tests pass before submitting PR

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- Django REST Framework documentation and community
- OpenAPI/Swagger specification
- All contributors and users of this project

---

## 📞 Support

If you have any questions or run into issues:

1. Check the [DEPLOYMENT.md](DEPLOYMENT.md) guide
2. Review the [API Documentation](http://127.0.0.1:8000/api/docs/)
3. Open an issue on GitHub

---

## 🗺️ Roadmap

- [ ] Add email notifications for patient assignments
- [ ] Implement appointment scheduling
- [ ] Add medical records file uploads
- [ ] Create patient portal frontend
- [ ] Add real-time notifications with WebSockets
- [ ] Implement API rate limiting
- [ ] Add multi-language support
- [ ] Create mobile app integration

---

**Made with ❤️ using Django REST Framework**

⭐ Star this repo if you find it helpful!
