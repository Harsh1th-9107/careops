# Frontend Integration Guide

This guide will help you connect your React/Next.js frontend with the CareOps backend.

## Step 1: Configure API Client

Create an API client in your frontend:

```javascript
// src/lib/api.js or src/utils/api.js

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1';

class ApiClient {
  constructor() {
    this.baseUrl = API_BASE_URL;
  }

  getToken() {
    return localStorage.getItem('access_token');
  }

  async request(endpoint, options = {}) {
    const token = this.getToken();
    const headers = {
      'Content-Type': 'application/json',
      ...options.headers,
    };

    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }

    const config = {
      ...options,
      headers,
    };

    const response = await fetch(`${this.baseUrl}${endpoint}`, config);
    
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Request failed');
    }

    return response.json();
  }

  // Auth methods
  async register(userData) {
    return this.request('/auth/register', {
      method: 'POST',
      body: JSON.stringify(userData),
    });
  }

  async login(credentials) {
    const response = await this.request('/auth/login', {
      method: 'POST',
      body: JSON.stringify(credentials),
    });
    
    localStorage.setItem('access_token', response.access_token);
    localStorage.setItem('refresh_token', response.refresh_token);
    
    return response;
  }

  async logout() {
    await this.request('/auth/logout', { method: 'POST' });
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
  }

  async getCurrentUser() {
    return this.request('/auth/me');
  }

  // Workspace methods
  async createWorkspace(data) {
    return this.request('/workspaces', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async getWorkspaces() {
    return this.request('/workspaces');
  }

  async getWorkspace(id) {
    return this.request(`/workspaces/${id}`);
  }

  async updateWorkspace(id, data) {
    return this.request(`/workspaces/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  }

  async activateWorkspace(id) {
    return this.request(`/workspaces/${id}/activate`, {
      method: 'POST',
    });
  }

  // Service methods
  async createService(data) {
    return this.request('/services', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async getServices(workspaceId = null) {
    const query = workspaceId ? `?workspace_id=${workspaceId}` : '';
    return this.request(`/services${query}`);
  }

  // Booking methods
  async createBooking(data) {
    return this.request('/bookings', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async getBookings(filters = {}) {
    const params = new URLSearchParams(filters);
    return this.request(`/bookings?${params}`);
  }

  async updateBooking(id, data) {
    return this.request(`/bookings/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  }

  // Contact methods
  async createContact(data) {
    return this.request('/contacts', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async getContacts() {
    return this.request('/contacts');
  }

  // Conversation methods
  async getConversations() {
    return this.request('/conversations');
  }

  async getConversation(id) {
    return this.request(`/conversations/${id}`);
  }

  async sendMessage(conversationId, data) {
    return this.request(`/conversations/${conversationId}/messages`, {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  // Form methods
  async createForm(data) {
    return this.request('/forms', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async getForms() {
    return this.request('/forms');
  }

  async getFormSubmissions(filters = {}) {
    const params = new URLSearchParams(filters);
    return this.request(`/forms/submissions?${params}`);
  }

  // Inventory methods
  async createInventoryItem(data) {
    return this.request('/inventory', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async getInventory() {
    return this.request('/inventory');
  }

  async updateInventoryItem(id, data) {
    return this.request(`/inventory/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  }

  // Dashboard methods
  async getDashboard() {
    return this.request('/dashboard');
  }
}

export const api = new ApiClient();
```

## Step 2: Create Auth Context (React)

```javascript
// src/context/AuthContext.jsx

import React, { createContext, useState, useEffect, useContext } from 'react';
import { api } from '../lib/api';

const AuthContext = createContext();

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    checkAuth();
  }, []);

  const checkAuth = async () => {
    try {
      const token = localStorage.getItem('access_token');
      if (token) {
        const userData = await api.getCurrentUser();
        setUser(userData);
      }
    } catch (error) {
      localStorage.removeItem('access_token');
      localStorage.removeItem('refresh_token');
    } finally {
      setLoading(false);
    }
  };

  const login = async (credentials) => {
    const response = await api.login(credentials);
    setUser(response.user);
    return response;
  };

  const logout = async () => {
    await api.logout();
    setUser(null);
  };

  const register = async (userData) => {
    const response = await api.register(userData);
    setUser(response.user);
    return response;
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, logout, register, checkAuth }}>
      {children}
    </AuthContext.Provider>
  );
}

export const useAuth = () => useContext(AuthContext);
```

## Step 3: Example Components

### Login Component

```javascript
// src/components/Login.jsx

import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { useNavigate } from 'react-router-dom';

export function Login() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    
    try {
      await login({ email, password });
      navigate('/dashboard');
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <form onSubmit={handleSubmit}>
      <h2>Login</h2>
      {error && <div className="error">{error}</div>}
      
      <input
        type="email"
        placeholder="Email"
        value={email}
        onChange={(e) => setEmail(e.target.value)}
        required
      />
      
      <input
        type="password"
        placeholder="Password"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
        required
      />
      
      <button type="submit">Login</button>
    </form>
  );
}
```

### Dashboard Component

```javascript
// src/components/Dashboard.jsx

import React, { useEffect, useState } from 'react';
import { api } from '../lib/api';

export function Dashboard() {
  const [dashboard, setDashboard] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadDashboard();
  }, []);

  const loadDashboard = async () => {
    try {
      const data = await api.getDashboard();
      setDashboard(data);
    } catch (error) {
      console.error('Failed to load dashboard:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <div>Loading...</div>;
  if (!dashboard) return <div>No data</div>;

  const { stats, recent_bookings, recent_alerts } = dashboard;

  return (
    <div className="dashboard">
      <h1>Dashboard</h1>
      
      <div className="stats-grid">
        <div className="stat-card">
          <h3>Today's Bookings</h3>
          <p className="stat-value">{stats.today_bookings}</p>
        </div>
        
        <div className="stat-card">
          <h3>Upcoming Bookings</h3>
          <p className="stat-value">{stats.upcoming_bookings}</p>
        </div>
        
        <div className="stat-card">
          <h3>New Inquiries</h3>
          <p className="stat-value">{stats.new_inquiries}</p>
        </div>
        
        <div className="stat-card">
          <h3>Pending Forms</h3>
          <p className="stat-value">{stats.pending_forms}</p>
        </div>
        
        <div className="stat-card alert">
          <h3>Overdue Forms</h3>
          <p className="stat-value">{stats.overdue_forms}</p>
        </div>
        
        <div className="stat-card alert">
          <h3>Low Stock Items</h3>
          <p className="stat-value">{stats.low_stock_items}</p>
        </div>
      </div>

      <div className="recent-section">
        <h2>Recent Bookings</h2>
        {recent_bookings.map(booking => (
          <div key={booking.id} className="booking-card">
            <h4>{booking.contact.name}</h4>
            <p>{booking.service_type.name}</p>
            <p>{new Date(booking.scheduled_at).toLocaleString()}</p>
            <span className={`status ${booking.status}`}>{booking.status}</span>
          </div>
        ))}
      </div>

      <div className="alerts-section">
        <h2>Active Alerts</h2>
        {recent_alerts.map(alert => (
          <div key={alert.id} className="alert-card">
            <h4>{alert.title}</h4>
            <p>{alert.description}</p>
            <span className="alert-type">{alert.alert_type}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
```

### Public Booking Form

```javascript
// src/components/PublicBookingForm.jsx

import React, { useState, useEffect } from 'react';
import { api } from '../lib/api';

export function PublicBookingForm({ workspaceId }) {
  const [services, setServices] = useState([]);
  const [formData, setFormData] = useState({
    service_type_id: '',
    scheduled_at: '',
    contact_name: '',
    contact_email: '',
    contact_phone: '',
    notes: ''
  });
  const [success, setSuccess] = useState(false);

  useEffect(() => {
    loadServices();
  }, []);

  const loadServices = async () => {
    const data = await api.getServices(workspaceId);
    setServices(data);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    try {
      await api.createBooking(formData);
      setSuccess(true);
      setFormData({
        service_type_id: '',
        scheduled_at: '',
        contact_name: '',
        contact_email: '',
        contact_phone: '',
        notes: ''
      });
    } catch (error) {
      alert('Booking failed: ' + error.message);
    }
  };

  if (success) {
    return (
      <div className="success-message">
        <h2>Booking Confirmed!</h2>
        <p>We've sent you a confirmation email.</p>
      </div>
    );
  }

  return (
    <form onSubmit={handleSubmit} className="booking-form">
      <h2>Book an Appointment</h2>
      
      <select
        value={formData.service_type_id}
        onChange={(e) => setFormData({...formData, service_type_id: e.target.value})}
        required
      >
        <option value="">Select a service</option>
        {services.map(service => (
          <option key={service.id} value={service.id}>
            {service.name} ({service.duration_minutes} min)
          </option>
        ))}
      </select>

      <input
        type="datetime-local"
        value={formData.scheduled_at}
        onChange={(e) => setFormData({...formData, scheduled_at: e.target.value})}
        required
      />

      <input
        type="text"
        placeholder="Your Name"
        value={formData.contact_name}
        onChange={(e) => setFormData({...formData, contact_name: e.target.value})}
        required
      />

      <input
        type="email"
        placeholder="Email"
        value={formData.contact_email}
        onChange={(e) => setFormData({...formData, contact_email: e.target.value})}
      />

      <input
        type="tel"
        placeholder="Phone"
        value={formData.contact_phone}
        onChange={(e) => setFormData({...formData, contact_phone: e.target.value})}
      />

      <textarea
        placeholder="Notes (optional)"
        value={formData.notes}
        onChange={(e) => setFormData({...formData, notes: e.target.value})}
      />

      <button type="submit">Book Appointment</button>
    </form>
  );
}
```

## Step 4: Environment Variables

Create `.env.local` in your frontend:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
```

## Step 5: CORS Configuration

Make sure your backend `.env` includes your frontend URL:

```env
CORS_ORIGINS=http://localhost:3000,http://localhost:5173,https://your-frontend-domain.com
```

## Step 6: Testing the Integration

1. Start the backend:
```bash
cd careops-backend
uvicorn main:app --reload
```

2. Start your frontend:
```bash
cd your-frontend-project
npm run dev
```

3. Test the flow:
   - Register/Login
   - Create workspace
   - Add services
   - View dashboard
   - Create bookings

## Common Issues

### CORS Errors
- Make sure your frontend URL is in `CORS_ORIGINS`
- Backend should be running on port 8000
- Check browser console for specific errors

### 401 Unauthorized
- Token might be expired
- Check if token is being sent in Authorization header
- Verify token is stored in localStorage

### Network Errors
- Verify backend is running
- Check API_BASE_URL is correct
- Ensure no firewall blocking requests

## Next Steps

1. Add error boundaries
2. Implement loading states
3. Add form validation
4. Set up real-time updates (WebSocket)
5. Add file upload for forms
6. Implement pagination
7. Add search and filters

Your backend is now fully integrated and ready to use with your frontend!
