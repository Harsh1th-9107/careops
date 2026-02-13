// API Service Layer for FastAPI Backend
// Update this URL when your FastAPI backend is deployed
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api/v1";

interface RequestOptions {
  method?: string;
  body?: unknown;
  headers?: Record<string, string>;
}

class ApiClient {
  private baseUrl: string;

  constructor(baseUrl: string) {
    this.baseUrl = baseUrl;
  }

  private getAuthHeaders(): Record<string, string> {
    const token = localStorage.getItem("auth_token");
    return token ? { Authorization: `Bearer ${token}` } : {};
  }

  async request<T>(endpoint: string, options: RequestOptions = {}): Promise<T> {
    const { method = "GET", body, headers = {} } = options;

    const response = await fetch(`${this.baseUrl}${endpoint}`, {
      method,
      headers: {
        "Content-Type": "application/json",
        ...this.getAuthHeaders(),
        ...headers,
      },
      body: body ? JSON.stringify(body) : undefined,
    });

    if (response.status === 401) {
      localStorage.removeItem("auth_token");
      localStorage.removeItem("auth_user");
      window.location.href = "/login";
      throw new Error("Unauthorized");
    }

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: "Request failed" }));
      throw new Error(error.detail || `HTTP ${response.status}`);
    }

    return response.json();
  }

  // Auth
  async login(email: string, password: string) {
    return this.request<{ access_token: string; user: User }>("/auth/login", {
      method: "POST",
      body: { email, password },
    });
  }

  async signup(data: { name: string; email: string; password: string; business_name?: string }) {
    return this.request<{ access_token: string; user: User }>("/auth/signup", {
      method: "POST",
      body: data,
    });
  }

  async getMe() {
    return this.request<User>("/auth/me");
  }

  // Contacts
  async getContacts() {
    return this.request<Contact[]>("/contacts");
  }

  async createContact(data: Partial<Contact>) {
    return this.request<Contact>("/contacts", { method: "POST", body: data });
  }

  async updateContact(id: string, data: Partial<Contact>) {
    return this.request<Contact>(`/contacts/${id}`, { method: "PATCH", body: data });
  }

  async deleteContact(id: string) {
    return this.request<void>(`/contacts/${id}`, { method: "DELETE" });
  }

  // Bookings
  async getBookings() {
    return this.request<Booking[]>("/bookings");
  }

  async createBooking(data: Partial<Booking>) {
    return this.request<Booking>("/bookings", { method: "POST", body: data });
  }

  async updateBooking(id: string, data: Partial<Booking>) {
    return this.request<Booking>(`/bookings/${id}`, { method: "PATCH", body: data });
  }

  // Conversations & Messages
  async getConversations() {
    return this.request<Conversation[]>("/conversations");
  }

  async getMessages(conversationId: string) {
    return this.request<Message[]>(`/conversations/${conversationId}/messages`);
  }

  async sendMessage(conversationId: string, content: string, channel: string = "email") {
    return this.request<Message>(`/conversations/${conversationId}/messages`, {
      method: "POST",
      body: { content, channel },
    });
  }

  // AI-powered reply suggestions
  async getAiReply(conversationId: string, context: string) {
    return this.request<{ suggestion: string }>(`/ai/suggest-reply`, {
      method: "POST",
      body: { conversation_id: conversationId, context },
    });
  }

  // Forms
  async getForms() {
    return this.request<Form[]>("/forms");
  }

  // Inventory
  async getInventory() {
    return this.request<InventoryItem[]>("/inventory");
  }

  async updateInventoryItem(id: string, data: Partial<InventoryItem>) {
    return this.request<InventoryItem>(`/inventory/${id}`, { method: "PATCH", body: data });
  }

  // Dashboard stats
  async getDashboardStats() {
    return this.request<DashboardStats>("/dashboard/stats");
  }

  // SMS via Twilio
  async sendSms(to: string, message: string) {
    return this.request<{ sid: string }>("/sms/send", {
      method: "POST",
      body: { to, message },
    });
  }

  // Email via SMTP
  async sendEmail(to: string, subject: string, body: string) {
    return this.request<{ message_id: string }>("/email/send", {
      method: "POST",
      body: { to, subject, body },
    });
  }
}

// Types
export interface User {
  id: string;
  name: string;
  email: string;
  role: "admin" | "staff";
  business_name?: string;
}

export interface Contact {
  id: string;
  name: string;
  email: string;
  phone?: string;
  status: string;
  created_at: string;
}

export interface Booking {
  id: string;
  contact_id: string;
  contact_name: string;
  service: string;
  date: string;
  time: string;
  status: "confirmed" | "pending" | "completed" | "no-show" | "cancelled";
  notes?: string;
}

export interface Conversation {
  id: string;
  contact_name: string;
  contact_email: string;
  last_message: string;
  time: string;
  unread: boolean;
  channel: "email" | "sms";
}

export interface Message {
  id: string;
  sender: string;
  content: string;
  time: string;
  incoming: boolean;
  channel: "email" | "sms";
}

export interface Form {
  id: string;
  name: string;
  status: string;
  contact_name: string;
  due_date: string;
}

export interface InventoryItem {
  id: string;
  name: string;
  quantity: number;
  threshold: number;
  unit: string;
}

export interface DashboardStats {
  today_bookings: number;
  upcoming_bookings: number;
  new_inquiries: number;
  pending_forms: number;
  low_stock_items: number;
  unread_messages: number;
}

export const api = new ApiClient(API_BASE_URL);
export default api;
