# Placement Portal Application (PPA)

## Tech Stack
- **Backend:** Flask, SQLAlchemy, SQLite, Redis, Celery
- **Frontend:** Vue 3 + Vue Router, Bootstrap 5, Vite dev server
- **Background Jobs:** Celery + Redis Beat

---

## Folder Structure
```
ppa_final/
├── README.md
├── backend/
│   ├── app.py              ← Flask app factory
│   ├── extensions.py       ← Shared db, cache, celery (no circular imports)
│   ├── tasks.py            ← Celery background tasks
│   ├── requirements.txt
│   ├── models/
│   │   └── database.py     ← All SQLAlchemy models + seed_admin()
│   ├── routes/
│   │   ├── auth.py
│   │   ├── admin.py
│   │   ├── company.py
│   │   ├── student.py
│   │   └── drives.py
│   └── uploads/            ← Resume files (auto-created)
│
└── frontend/
    ├── index.html          ← Vite entry point
    ├── package.json
    ├── vite.config.js
    └── src/
        ├── main.js
        ├── App.vue
        ├── router/
        │   └── index.js
        └── components/
            ├── LoginPage.vue
            ├── RegisterStudent.vue
            ├── RegisterCompany.vue
            ├── AdminDashboard.vue
            ├── AdminCompanies.vue
            ├── AdminStudents.vue
            ├── AdminDrives.vue
            ├── CompanyDashboard.vue
            ├── CompanyApplications.vue
            ├── CreateDrive.vue
            ├── StudentDashboard.vue
            ├── StudentDrives.vue
            ├── StudentHistory.vue
            └── StudentProfile.vue
```

---

## Setup & Run

### Prerequisites
- Python 3.10+
- Node.js 18+
- Redis server

### Step 1 — Start Redis
```bash
redis-server
```

### Step 2 — Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
# Runs on http://localhost:5000
# Admin auto-seeded: username=admin / password=Admin@1234
```

### Step 3 — Frontend
```bash
cd frontend
npm install
npm run dev
# Runs on http://localhost:8080
```

### Step 4 — Celery Worker (background jobs)
```bash
cd backend
source venv/bin/activate
celery -A tasks worker --loglevel=info

# Separate terminal for Beat scheduler
celery -A tasks beat --loglevel=info
```

### Optional — Email config (for job notifications)
```bash
export SMTP_HOST=smtp.gmail.com
export SMTP_PORT=587
export SMTP_USER=your@gmail.com
export SMTP_PASS=your_app_password
```
Without SMTP config, jobs run but emails are skipped and logged to console.

---

## Default Admin Credentials
| Field    | Value         |
|----------|---------------|
| Username | `admin`       |
| Password | `Admin@1234`  |

---

## All Bugs Fixed
| Bug | Fix Applied |
|-----|-------------|
| Circular import (tasks→app→tasks) | Shared `extensions.py` holds celery instance |
| `cache.cached(key_prefix=lambda)` TypeError | Manual `cache.get/set` with string keys |
| CORS + session cookie 403 | `SESSION_COOKIE_SAMESITE=Lax` + proper CORS origins |
| Missing `flask-caching` in requirements | Fixed in `requirements.txt` |
| Stray `{backend` folder in zip | Clean rebuild, no accidental folders |
| Single HTML file (not Vue structure) | Proper `.vue` components in `src/components/` |
