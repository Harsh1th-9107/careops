# CareOps Backend API

Complete FastAPI backend for the CareOps unified operations platform.

## Features

✅ **Complete Authentication System**
- JWT-based authentication
- Owner and Staff roles
- Secure password hashing

✅ **Workspace Management**
- Multi-workspace support
- Owner-controlled configuration
- Activation workflow

✅ **Booking System**
- Public booking pages
- Service type configuration
- Availability management
- Status tracking (Pending, Confirmed, Completed, No-Show)

✅ **Contact & Communication**
- Unified inbox
- Email integration (SMTP)
- SMS integration (Twilio)
- Conversation threading

✅ **Form Management**
- Custom form builder
- Automatic post-booking form delivery
- Status tracking (Pending, Overdue, Completed)
- Service type mapping

✅ **Inventory Management**
- Resource tracking
- Low-stock alerts
- Usage forecasting

✅ **Automation Engine**
- Event-based triggers
- Welcome messages
- Booking confirmations
- Reminders
- Form requests
- Inventory alerts

✅ **Dashboard & Analytics**
- Real-time stats
- Booking overview
- Conversation metrics
- Form completion tracking
- Alert management

## Tech Stack

- **Framework**: FastAPI
- **Database**: PostgreSQL
- **ORM**: SQLAlchemy
- **Authentication**: JWT (python-jose)
- **Email**: aiosmtplib
- **SMS**: Twilio
- **Task Queue**: Celery + Redis (optional)
- **Deployment**: Docker

## Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL 15+
- Redis (optional, for task queue)

### Option 1: Docker (Recommended)

```bash
# Clone the repository
git clone <your-repo-url>
cd careops-backend

# Create .env file
cp .env.example .env

# Edit .env with your configuration
nano .env

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f backend

# API will be available at http://localhost:8000
# API docs at http://localhost:8000/docs
```

### Option 2: Local Development

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Edit .env with your configuration

# Set up database
# Make sure PostgreSQL is running and create database:
createdb careops_db

# Run migrations (tables will be created automatically)
python -c "from app.database import Base, engine; Base.metadata.create_all(bind=engine)"

# Start the server
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# API will be available at http://localhost:8000
# API docs at http://localhost:8000/docs
```

## Environment Variables

Key environment variables (see `.env.example` for full list):

```env
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/careops_db

# JWT
SECRET_KEY=your-secret-key-change-this
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Email (SMTP)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password

# SMS (Twilio)
TWILIO_ACCOUNT_SID=your-account-sid
TWILIO_AUTH_TOKEN=your-auth-token
TWILIO_PHONE_NUMBER=+1234567890

# CORS
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

## API Documentation

Once the server is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints Overview

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login
- `GET /api/v1/auth/me` - Get current user

### Workspaces
- `POST /api/v1/workspaces` - Create workspace
- `GET /api/v1/workspaces` - List workspaces
- `GET /api/v1/workspaces/{id}` - Get workspace
- `PUT /api/v1/workspaces/{id}` - Update workspace
- `POST /api/v1/workspaces/{id}/activate` - Activate workspace

### Services
- `POST /api/v1/services` - Create service type
- `GET /api/v1/services` - List services (public)
- `GET /api/v1/services/{id}` - Get service details

### Bookings
- `POST /api/v1/bookings` - Create booking (public)
- `GET /api/v1/bookings` - List bookings
- `PUT /api/v1/bookings/{id}` - Update booking
- `DELETE /api/v1/bookings/{id}` - Cancel booking

### Contacts
- `POST /api/v1/contacts` - Create contact
- `GET /api/v1/contacts` - List contacts

### Conversations & Messages
- `GET /api/v1/conversations` - List conversations
- `GET /api/v1/conversations/{id}` - Get conversation
- `POST /api/v1/conversations/{id}/messages` - Send message

### Forms
- `POST /api/v1/forms` - Create form
- `GET /api/v1/forms` - List forms
- `GET /api/v1/forms/submissions` - List submissions

### Inventory
- `POST /api/v1/inventory` - Create inventory item
- `GET /api/v1/inventory` - List inventory
- `PUT /api/v1/inventory/{id}` - Update inventory

### Dashboard
- `GET /api/v1/dashboard` - Get dashboard stats

## Database Schema

The system includes the following main entities:

- **Users** - Authentication and authorization
- **Workspaces** - Multi-tenant organization
- **Contacts** - Customer/lead information
- **Conversations** - Communication threads
- **Messages** - Email/SMS messages
- **ServiceTypes** - Bookable services
- **Bookings** - Scheduled appointments
- **Forms** - Custom forms
- **FormSubmissions** - Form responses
- **InventoryItems** - Resource tracking
- **Alerts** - System notifications
- **Integrations** - External service connections

## Connecting to Frontend

Your frontend should:

1. **Set API base URL**:
```javascript
const API_BASE_URL = 'http://localhost:8000/api/v1';
```

2. **Handle Authentication**:
```javascript
// Login
const response = await fetch(`${API_BASE_URL}/auth/login`, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ email, password })
});

const { access_token } = await response.json();
localStorage.setItem('token', access_token);
```

3. **Include Token in Requests**:
```javascript
const response = await fetch(`${API_BASE_URL}/dashboard`, {
  headers: {
    'Authorization': `Bearer ${token}`,
    'Content-Type': 'application/json'
  }
});
```

## Integration Setup

### Email (Gmail Example)

1. Enable 2-factor authentication on Gmail
2. Generate App Password: https://myaccount.google.com/apppasswords
3. Update `.env`:
```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-16-char-app-password
```

### SMS (Twilio)

1. Sign up at https://www.twilio.com
2. Get Account SID and Auth Token
3. Get a Twilio phone number
4. Update `.env`:
```env
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your-auth-token
TWILIO_PHONE_NUMBER=+1234567890
```

## Automation Workflows

The system automatically:

1. **New Contact** → Send welcome message
2. **Booking Created** → Send confirmation + linked forms
3. **24h Before Booking** → Send reminder
4. **Low Inventory** → Create alert + email owner
5. **Overdue Form** → Create alert
6. **Staff Reply** → Pause automation

## Testing

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests
pytest
```

## Deployment

### Railway/Render/Heroku

1. Push code to GitHub
2. Connect repository to platform
3. Set environment variables
4. Deploy!

### Manual VPS Deployment

```bash
# Install dependencies
sudo apt update
sudo apt install python3.11 postgresql nginx

# Set up database
sudo -u postgres createdb careops_db

# Clone and setup
git clone <repo>
cd careops-backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Configure nginx as reverse proxy
# Use systemd or supervisor to run uvicorn
```

## Production Checklist

- [ ] Change `SECRET_KEY` to a strong random value
- [ ] Set `DEBUG=False`
- [ ] Use production database (not SQLite)
- [ ] Configure proper CORS origins
- [ ] Set up SSL/HTTPS
- [ ] Configure email/SMS credentials
- [ ] Set up monitoring and logging
- [ ] Configure database backups
- [ ] Set up rate limiting

## Troubleshooting

**Database connection issues**:
```bash
# Check PostgreSQL is running
sudo systemctl status postgresql

# Test connection
psql -U careops_user -d careops_db
```

**Import errors**:
```bash
# Make sure you're in venv
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

**Port already in use**:
```bash
# Find process using port 8000
lsof -i :8000

# Kill process
kill -9 <PID>
```

## Support

For issues or questions:
1. Check API documentation at `/docs`
2. Review this README
3. Check logs: `docker-compose logs backend`

## License

MIT License - See LICENSE file for details
