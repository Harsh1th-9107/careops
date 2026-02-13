# CareOps Backend - Quick Reference

## 🚀 Quick Start Commands

### Using Docker (Recommended)
```bash
# Setup
cp .env.example .env
# Edit .env with your config
docker-compose up -d

# View logs
docker-compose logs -f backend

# Stop
docker-compose down
```

### Local Development
```bash
# Setup
./setup.sh

# Or manually:
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env
uvicorn main:app --reload

# Access
http://localhost:8000/docs
```

## 📁 Project Structure

```
careops-backend/
├── app/
│   ├── routes/           # API endpoints
│   │   ├── auth.py       # Authentication
│   │   ├── workspaces.py # Workspace management
│   │   ├── bookings.py   # Booking system
│   │   ├── dashboard.py  # Dashboard stats
│   │   └── additional_routes.py  # Services, contacts, forms, inventory
│   ├── services/         # Business logic
│   │   ├── email_service.py      # Email integration
│   │   ├── sms_service.py        # SMS integration
│   │   └── automation_service.py # Automation engine
│   ├── models.py         # Database models
│   ├── schemas.py        # Pydantic validation
│   ├── database.py       # Database connection
│   ├── auth.py           # Auth utilities
│   └── config.py         # Configuration
├── main.py               # FastAPI app
├── requirements.txt      # Dependencies
├── docker-compose.yml    # Docker setup
├── .env.example          # Environment template
└── README.md             # Full documentation
```

## 🔑 Key Features

### ✅ Implemented
- JWT Authentication (Owner & Staff roles)
- Multi-workspace support
- Public booking pages
- Email & SMS integrations
- Unified inbox
- Form management with auto-delivery
- Inventory tracking with alerts
- Real-time dashboard
- Event-based automation
- RESTful API with Swagger docs

### 🎯 Business Flow
1. **Owner creates workspace** → Sets up business
2. **Configures integrations** → Email/SMS
3. **Creates services** → Defines offerings
4. **Adds availability** → Sets schedule
5. **Activates workspace** → Goes live
6. **Customers book** → Public forms
7. **Automation runs** → Confirmations, reminders
8. **Staff manages** → Inbox, bookings, forms
9. **Owner monitors** → Dashboard, alerts

## 🔌 API Endpoints

### Authentication
```
POST   /api/v1/auth/register      # Register user
POST   /api/v1/auth/login         # Login
GET    /api/v1/auth/me            # Get current user
```

### Workspaces
```
POST   /api/v1/workspaces         # Create workspace
GET    /api/v1/workspaces         # List workspaces
GET    /api/v1/workspaces/{id}    # Get workspace
PUT    /api/v1/workspaces/{id}    # Update workspace
POST   /api/v1/workspaces/{id}/activate  # Activate
```

### Services
```
POST   /api/v1/services           # Create service
GET    /api/v1/services           # List services (public)
GET    /api/v1/services/{id}      # Get service
```

### Bookings
```
POST   /api/v1/bookings           # Create booking (public)
GET    /api/v1/bookings           # List bookings
GET    /api/v1/bookings/{id}      # Get booking
PUT    /api/v1/bookings/{id}      # Update booking
```

### Contacts & Messages
```
POST   /api/v1/contacts           # Create contact
GET    /api/v1/contacts           # List contacts
GET    /api/v1/conversations      # List conversations
GET    /api/v1/conversations/{id} # Get conversation
POST   /api/v1/conversations/{id}/messages  # Send message
```

### Forms
```
POST   /api/v1/forms              # Create form
GET    /api/v1/forms              # List forms
GET    /api/v1/forms/submissions  # List submissions
```

### Inventory
```
POST   /api/v1/inventory          # Create item
GET    /api/v1/inventory          # List items
PUT    /api/v1/inventory/{id}     # Update item
```

### Dashboard
```
GET    /api/v1/dashboard          # Get all stats
```

## ⚙️ Environment Variables (Critical)

```env
# Database (Required)
DATABASE_URL=postgresql://user:pass@localhost:5432/careops_db

# JWT (Required - CHANGE IN PRODUCTION!)
SECRET_KEY=your-secret-key-here

# Email (At least one required)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password

# SMS (Optional but recommended)
TWILIO_ACCOUNT_SID=ACxxxx
TWILIO_AUTH_TOKEN=xxxx
TWILIO_PHONE_NUMBER=+1234567890

# CORS (Add your frontend URL)
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

## 🔄 Automation Rules

The system automatically:

1. **New Contact** → Welcome message (email/SMS)
2. **Booking Created** → Confirmation + send linked forms
3. **24h Before Booking** → Reminder
4. **Low Inventory** → Alert + email owner
5. **Form Overdue** → Create alert
6. **Staff Reply** → Pause automation

## 📊 Database Models

### Core Entities
- **User** - Authentication & roles
- **Workspace** - Multi-tenant organization
- **Contact** - Customer records
- **Conversation** - Communication threads
- **Message** - Email/SMS messages
- **ServiceType** - Bookable services
- **Booking** - Appointments
- **Form** - Custom forms
- **FormSubmission** - Form responses
- **InventoryItem** - Resource tracking
- **Alert** - System notifications

## 🔐 Security

- Passwords hashed with bcrypt
- JWT tokens for authentication
- Role-based access (Owner/Staff)
- CORS protection
- SQL injection prevention (SQLAlchemy ORM)

## 🚢 Deployment

### Quick Deploy Options

1. **Railway** (easiest)
   - Connect GitHub repo
   - Add environment variables
   - Deploy!

2. **Render**
   - Connect repo
   - Add PostgreSQL database
   - Set env vars
   - Deploy

3. **Heroku**
   - Use Heroku Postgres
   - Set buildpack to Python
   - Configure env vars

4. **VPS (DigitalOcean, Linode)**
   - Clone repo
   - Set up PostgreSQL
   - Use Nginx + Gunicorn/Uvicorn
   - Set up SSL

## 🧪 Testing

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Create test file
# tests/test_auth.py

# Run tests
pytest
```

## 📞 Support & Troubleshooting

### Common Issues

**Can't connect to database**
- Check DATABASE_URL in .env
- Verify PostgreSQL is running
- Test connection: `psql -U user -d careops_db`

**CORS errors**
- Add frontend URL to CORS_ORIGINS
- Restart backend after .env changes

**401 Unauthorized**
- Check if token is expired
- Verify Authorization header format: `Bearer <token>`

**Email not sending**
- Verify SMTP credentials
- For Gmail: use App Password, not regular password
- Check spam folder

**SMS not working**
- Verify Twilio credentials
- Check phone number format (+1234567890)
- Ensure account has credit

## 📚 Additional Resources

- **Full Documentation**: README.md
- **Frontend Integration**: FRONTEND_INTEGRATION.md
- **API Docs**: http://localhost:8000/docs (when running)
- **Database Schema**: See models.py

## 💡 Tips

1. **Always** change SECRET_KEY in production
2. Use environment variables, never hardcode secrets
3. Enable DEBUG=False in production
4. Set up database backups
5. Monitor logs regularly
6. Use HTTPS in production
7. Implement rate limiting for public endpoints
8. Keep dependencies updated

## 🎯 Next Steps

1. Start backend: `docker-compose up -d` or `uvicorn main:app --reload`
2. Visit API docs: http://localhost:8000/docs
3. Register a user (owner)
4. Create workspace
5. Configure integrations
6. Add services
7. Activate workspace
8. Connect frontend
9. Test booking flow
10. Deploy to production

Happy coding! 🚀
