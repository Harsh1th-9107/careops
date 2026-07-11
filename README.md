# CareOps

CareOps is a unified operations platform for small service businesses (think clinics, salons, studios, and similar appointment-driven businesses). It combines booking, client communication, forms, and inventory tracking into a single dashboard, with an AI-assisted layer (Google Gemini) and automation engine to handle routine tasks like reminders and follow-ups.

The project is a monorepo with two parts:

- **`backend/`** — a FastAPI + PostgreSQL REST API
- **`frontend/`** — a React + TypeScript single-page app (Vite, shadcn-ui, Tailwind CSS)

## Features

- **Authentication** — JWT-based auth with Owner and Staff roles
- **Workspaces** — multi-workspace (multi-tenant) support with an activation workflow
- **Bookings** — public booking pages, service configuration, availability, and status tracking (Pending / Confirmed / Completed / No-Show)
- **Unified inbox** — threaded conversations across Email (SMTP) and SMS (Twilio)
- **Forms** — custom form builder with automatic post-booking delivery and status tracking
- **Inventory** — resource tracking with low-stock alerts and usage forecasting
- **Automation engine** — event-based triggers for welcome messages, booking confirmations, reminders, form requests, and inventory alerts
- **Dashboard & analytics** — real-time stats across bookings, conversations, and forms
- **AI features** — Gemini-powered assistance (see `backend/AI_FEATURES.md`)

## Tech stack

| Layer | Technology |
|---|---|
| Backend framework | FastAPI |
| Database | PostgreSQL (via SQLAlchemy + asyncpg/psycopg2) |
| Auth | JWT (python-jose), bcrypt password hashing |
| Email | aiosmtplib (SMTP) |
| SMS | Twilio |
| Task queue | Celery + Redis (optional) |
| AI | Google Gemini (`google-generativeai`) |
| Frontend build | Vite + TypeScript |
| UI | React 18, shadcn-ui, Radix UI, Tailwind CSS |
| Frontend state/data | TanStack Query, React Hook Form, Zod |
| Testing | Vitest, Testing Library |
| Deployment | Docker / docker-compose |

## Project structure

```
careops/
├── backend/               # FastAPI application
│   ├── app/
│   │   ├── routes/        # API route modules (auth, bookings, forms, inventory, inbox, workspaces, dashboard...)
│   │   ├── services/      # ai_service, automation_service, email_service, sms_service
│   │   ├── models.py      # SQLAlchemy models
│   │   ├── schemas.py     # Pydantic schemas
│   │   ├── auth.py        # Auth/JWT logic
│   │   ├── config.py      # Settings
│   │   └── database.py    # DB session/engine setup
│   ├── main.py             # App entrypoint
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── docker-compose.yml
│   └── setup.sh
└── frontend/               # React + Vite SPA
    ├── src/
    │   ├── pages/          # Dashboard, Bookings, Contacts, Inbox, Forms, Inventory, Login, Signup, Onboarding, Settings...
    │   ├── components/
    │   ├── contexts/
    │   ├── hooks/
    │   └── lib/
    ├── package.json
    └── vite.config.ts
```

## Getting started

### Prerequisites

- Python 3.11+
- Node.js & npm
- PostgreSQL 15+
- Redis (optional, only needed for the Celery task queue)

### Backend setup

```bash
cd backend

# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
# edit .env with your database, JWT, SMTP, Twilio, and Gemini settings

# Create the database
createdb careops_db

# Create tables
python -c "from app.database import Base, engine; Base.metadata.create_all(bind=engine)"

# Run the API
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`, with interactive docs at `http://localhost:8000/docs` (Swagger) and `http://localhost:8000/redoc`.

Alternatively, run everything (Postgres, Redis, backend) with Docker:

```bash
cd backend
cp .env.example .env
docker-compose up -d --build
```

Or use the interactive helper script: `./backend/setup.sh`.

### Frontend setup

```bash
cd frontend
npm install
npm run dev
```

By default the frontend expects the API at `http://localhost:8000/api/v1` — check `frontend/.env` and update it if your backend runs elsewhere.

Other useful scripts:

```bash
npm run build       # production build
npm run lint        # run ESLint
npm run test        # run Vitest tests once
npm run test:watch  # run Vitest in watch mode
```

## Key environment variables (backend)

See `backend/.env.example` for the full list. Highlights:

```env
DATABASE_URL=postgresql://user:password@localhost:5432/careops_db
SECRET_KEY=your-secret-key-change-this-in-production
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

SMTP_HOST=smtp.gmail.com
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password

TWILIO_ACCOUNT_SID=your-twilio-account-sid
TWILIO_AUTH_TOKEN=your-twilio-auth-token
TWILIO_PHONE_NUMBER=+1234567890

GEMINI_API_KEY=your-gemini-api-key-here
AI_ENABLED=true
```

## API overview

All endpoints are prefixed with `/api/v1`.

| Area | Endpoints |
|---|---|
| Auth | `POST /auth/register`, `POST /auth/login`, `GET /auth/me` |
| Workspaces | `POST /workspaces`, `GET /workspaces`, `GET /workspaces/{id}`, `PUT /workspaces/{id}`, `POST /workspaces/{id}/activate` |
| Services | `POST /services`, `GET /services`, `GET /services/{id}` |
| Bookings | `POST /bookings`, `GET /bookings`, `PUT /bookings/{id}`, `DELETE /bookings/{id}` |
| Contacts | `POST /contacts`, `GET /contacts` |
| Conversations | `GET /conversations`, `GET /conversations/{id}`, `POST /conversations/{id}/messages` |
| Forms | `POST /forms`, `GET /forms`, `GET /forms/submissions` |
| Inventory | `POST /inventory`, `GET /inventory`, `PUT /inventory/{id}` |
| Dashboard | `GET /dashboard` |

Full request/response schemas are available via the Swagger UI once the backend is running.

## Data model

Core entities: `Users`, `Workspaces`, `Contacts`, `Conversations`, `Messages`, `ServiceTypes`, `Bookings`, `Forms`, `FormSubmissions`, `InventoryItems`, `Alerts`, `Integrations`.

## Additional docs

The `backend/` folder includes more detailed notes worth checking:

- `AI_FEATURES.md` — AI/Gemini feature details
- `FEATURES_COMPLETE.md` — feature completion checklist
- `FRONTEND_INTEGRATION.md` — how the frontend should talk to the API
- `INTEGRATION_CHECKLIST.md` — integration checklist
- `QUICKSTART.md` — condensed quickstart

## License

No license file is currently included in this repository. Add one (e.g. MIT) if you intend for others to use or contribute to this project.
