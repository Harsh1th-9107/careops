# Integration Checklist - Connect Backend to Your Frontend

Follow this checklist to integrate the CareOps backend with your React/Next.js frontend.

## ✅ Phase 1: Backend Setup (15 minutes)

### Step 1: Start Backend
- [ ] Clone/download backend code
- [ ] Copy `.env.example` to `.env`
- [ ] Update DATABASE_URL (use PostgreSQL)
- [ ] Set SECRET_KEY to random string
- [ ] Configure email (Gmail recommended)
- [ ] Add your frontend URL to CORS_ORIGINS
- [ ] Run `docker-compose up -d` OR `./setup.sh`
- [ ] Verify: Visit http://localhost:8000/docs
- [ ] Test: Click "Try it out" on /health endpoint

### Step 2: Test Core Endpoints
- [ ] Register a user via /auth/register in Swagger UI
- [ ] Copy the access_token from response
- [ ] Click "Authorize" button (top right)
- [ ] Paste token in format: Bearer YOUR_TOKEN
- [ ] Test /auth/me endpoint
- [ ] Create a workspace via /workspaces
- [ ] Verify workspace created successfully

## ✅ Phase 2: Frontend Integration (30 minutes)

### Step 3: Setup API Client
- [ ] Create `src/lib/api.js` (or `src/utils/api.js`)
- [ ] Copy API client code from FRONTEND_INTEGRATION.md
- [ ] Update API_BASE_URL to backend URL
- [ ] Test by logging API responses

### Step 4: Setup Authentication
- [ ] Create `src/context/AuthContext.jsx`
- [ ] Copy AuthContext code from FRONTEND_INTEGRATION.md
- [ ] Wrap your app with AuthProvider
- [ ] Create login page/component
- [ ] Test login flow
- [ ] Verify token stored in localStorage
- [ ] Test protected routes

### Step 5: Connect Key Features
- [ ] Dashboard: Fetch and display stats
- [ ] Bookings: List and create bookings
- [ ] Services: Display available services
- [ ] Contacts: Show contact list
- [ ] Inbox: Display conversations

## ✅ Phase 3: Core Flows (45 minutes)

### Step 6: Owner Onboarding Flow
- [ ] User registration works
- [ ] Workspace creation works
- [ ] Service type creation works
- [ ] Availability slots can be added
- [ ] Forms can be created
- [ ] Forms can be linked to services
- [ ] Workspace activation works

### Step 7: Public Booking Flow
- [ ] Public booking page displays services
- [ ] Customer can fill booking form
- [ ] Booking creates contact automatically
- [ ] Confirmation message shows
- [ ] Check backend: booking appears in database
- [ ] Check: welcome message sent (if email configured)

### Step 8: Staff Daily Flow
- [ ] Staff can login
- [ ] Dashboard shows correct stats
- [ ] Booking list displays
- [ ] Booking status can be updated
- [ ] Inbox shows conversations
- [ ] Staff can send messages
- [ ] Form submissions are visible

## ✅ Phase 4: Testing & Polish (30 minutes)

### Step 9: Test Automation
- [ ] Create a booking
- [ ] Verify confirmation email sent (check spam)
- [ ] Verify forms automatically sent
- [ ] Update inventory to low stock
- [ ] Verify alert appears on dashboard
- [ ] Send staff message in conversation
- [ ] Verify automation paused for that conversation

### Step 10: Error Handling
- [ ] Test with invalid credentials
- [ ] Test with expired token
- [ ] Test with network errors
- [ ] Add loading states to all async operations
- [ ] Add error messages to forms
- [ ] Test CORS (from your frontend domain)

### Step 11: UI/UX Polish
- [ ] Add loading spinners
- [ ] Add success/error notifications
- [ ] Format dates properly
- [ ] Add empty states
- [ ] Make it mobile responsive
- [ ] Add navigation between sections

## ✅ Phase 5: Production Preparation

### Step 12: Security
- [ ] Change SECRET_KEY to strong random value
- [ ] Set DEBUG=False
- [ ] Use production database (not SQLite)
- [ ] Add HTTPS to CORS_ORIGINS
- [ ] Never commit .env file
- [ ] Review all environment variables

### Step 13: Deployment
- [ ] Deploy backend (Railway/Render/Heroku)
- [ ] Set all environment variables on platform
- [ ] Test deployed backend API
- [ ] Update frontend API_BASE_URL to production
- [ ] Deploy frontend
- [ ] Test complete flow end-to-end

## 🐛 Troubleshooting Guide

### Backend won't start
- Check PostgreSQL is running
- Verify DATABASE_URL format
- Check for port conflicts (8000)
- Review docker logs: `docker-compose logs backend`

### CORS errors in browser
- Add frontend URL to CORS_ORIGINS
- Include http:// or https://
- Restart backend after .env changes
- Clear browser cache

### 401 Unauthorized errors
- Check token format: `Bearer <token>`
- Verify token not expired (30 min default)
- Check user is active in database
- Try logging in again

### Emails not sending
- Use Gmail App Password (not regular password)
- Check SMTP settings in .env
- Look for error logs in backend
- Test with Mailtrap.io for development

### Database errors
- Check DATABASE_URL is correct
- Verify database exists
- Run migrations if needed
- Check PostgreSQL logs

### Frontend can't reach backend
- Verify backend is running (check http://localhost:8000/docs)
- Check API_BASE_URL in frontend
- Check network tab in browser DevTools
- Verify no firewall blocking

## 📝 Quick Test Script

Run this in browser console after login:

```javascript
// Test API connection
const token = localStorage.getItem('access_token');

fetch('http://localhost:8000/api/v1/dashboard', {
  headers: {
    'Authorization': `Bearer ${token}`,
    'Content-Type': 'application/json'
  }
})
.then(r => r.json())
.then(data => console.log('Dashboard data:', data))
.catch(err => console.error('Error:', err));
```

## 🎉 Success Criteria

Your integration is successful when:

1. ✅ Users can register and login
2. ✅ Dashboard shows live data
3. ✅ Public booking form works
4. ✅ Bookings appear in backend
5. ✅ Email confirmations send
6. ✅ Staff can view and manage data
7. ✅ No CORS errors
8. ✅ No 401/403 errors
9. ✅ UI is responsive
10. ✅ Everything works on deployed version

## 📞 Need Help?

1. Check Swagger UI: http://localhost:8000/docs
2. Review README.md for detailed docs
3. Check FRONTEND_INTEGRATION.md for examples
4. Review browser console for errors
5. Check backend logs for server errors
6. Use Postman to test API directly

## 🚀 Next Features to Add

After basic integration works:

- [ ] Real-time updates (WebSocket)
- [ ] File upload for forms
- [ ] Calendar view for bookings
- [ ] Email templates customization
- [ ] SMS templates
- [ ] Advanced search and filters
- [ ] Export data (CSV, PDF)
- [ ] User permissions management
- [ ] Audit logs
- [ ] Analytics and reports

Good luck with your integration! 🎯
