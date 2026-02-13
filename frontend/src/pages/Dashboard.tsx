import {
  Calendar,
  MessageSquare,
  FileText,
  Package,
  AlertTriangle,
  ArrowUpRight,
  TrendingUp,
  Clock,
  CheckCircle2,
  XCircle,
  Users,
} from "lucide-react";
import PageHeader from "@/components/layout/PageHeader";
import { Button } from "@/components/ui/button";
import { useNavigate } from "react-router-dom";

const stats = [
  { label: "Today's Bookings", value: "8", icon: Calendar, change: "+2 from yesterday", color: "text-primary" },
  { label: "New Leads", value: "12", icon: Users, change: "+5 this week", color: "text-accent" },
  { label: "Pending Forms", value: "6", icon: FileText, change: "3 overdue", color: "text-warning" },
  { label: "Low Stock Items", value: "2", icon: Package, change: "Action needed", color: "text-destructive" },
];

const upcomingBookings = [
  { time: "9:00 AM", client: "Sarah Johnson", service: "Initial Consultation", status: "confirmed" },
  { time: "10:30 AM", client: "Mike Peters", service: "Follow-up Session", status: "confirmed" },
  { time: "1:00 PM", client: "Emma Wilson", service: "Assessment", status: "pending" },
  { time: "3:00 PM", client: "James Brown", service: "Intake Meeting", status: "confirmed" },
  { time: "4:30 PM", client: "Lisa Chen", service: "Review Session", status: "pending" },
];

const alerts = [
  { type: "warning", message: "3 forms overdue for completion", link: "/forms", icon: FileText },
  { type: "error", message: "2 inventory items critically low", link: "/inventory", icon: Package },
  { type: "info", message: "5 unread messages in inbox", link: "/inbox", icon: MessageSquare },
  { type: "warning", message: "1 booking unconfirmed for today", link: "/bookings", icon: AlertTriangle },
];

const recentConversations = [
  { name: "Sarah Johnson", message: "Thanks for the confirmation!", time: "2m ago", unread: true },
  { name: "Mike Peters", message: "Can I reschedule to Thursday?", time: "15m ago", unread: true },
  { name: "Emma Wilson", message: "I've completed the intake form", time: "1h ago", unread: false },
  { name: "David Kim", message: "What documents do I need?", time: "3h ago", unread: false },
];

const Dashboard = () => {
  const navigate = useNavigate();

  return (
    <div className="page-enter">
      <PageHeader
        title="Dashboard"
        subtitle="Welcome back! Here's what's happening today."
        actions={
          <Button onClick={() => navigate("/bookings")} size="sm">
            <Calendar className="w-4 h-4 mr-2" />
            New Booking
          </Button>
        }
      />

      <div className="p-8 space-y-8">
        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {stats.map((stat) => (
            <div key={stat.label} className="stat-card">
              <div className="flex items-center justify-between mb-3">
                <stat.icon className={`w-5 h-5 ${stat.color}`} />
                <ArrowUpRight className="w-4 h-4 text-muted-foreground" />
              </div>
              <p className="text-3xl font-bold text-foreground">{stat.value}</p>
              <p className="text-sm text-muted-foreground mt-1">{stat.label}</p>
              <p className="text-xs text-muted-foreground mt-2 flex items-center gap-1">
                <TrendingUp className="w-3 h-3" />
                {stat.change}
              </p>
            </div>
          ))}
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Upcoming Bookings */}
          <div className="lg:col-span-2 bg-card rounded-xl border border-border">
            <div className="flex items-center justify-between px-5 py-4 border-b border-border">
              <h2 className="font-semibold text-foreground flex items-center gap-2">
                <Calendar className="w-4 h-4 text-primary" />
                Today's Schedule
              </h2>
              <Button variant="ghost" size="sm" onClick={() => navigate("/bookings")}>
                View all
              </Button>
            </div>
            <div className="divide-y divide-border">
              {upcomingBookings.map((booking, i) => (
                <div key={i} className="flex items-center gap-4 px-5 py-3 hover:bg-muted/50 transition-colors">
                  <div className="text-sm font-mono text-muted-foreground w-20">{booking.time}</div>
                  <div className="flex-1">
                    <p className="text-sm font-medium text-foreground">{booking.client}</p>
                    <p className="text-xs text-muted-foreground">{booking.service}</p>
                  </div>
                  <span
                    className={`text-xs font-medium px-2.5 py-1 rounded-full ${
                      booking.status === "confirmed"
                        ? "bg-success/10 text-success"
                        : "bg-warning/10 text-warning"
                    }`}
                  >
                    {booking.status}
                  </span>
                </div>
              ))}
            </div>
          </div>

          {/* Alerts */}
          <div className="bg-card rounded-xl border border-border">
            <div className="flex items-center justify-between px-5 py-4 border-b border-border">
              <h2 className="font-semibold text-foreground flex items-center gap-2">
                <AlertTriangle className="w-4 h-4 text-warning" />
                Alerts
              </h2>
            </div>
            <div className="p-3 space-y-2">
              {alerts.map((alert, i) => (
                <button
                  key={i}
                  onClick={() => navigate(alert.link)}
                  className={`w-full flex items-center gap-3 px-3 py-3 rounded-lg text-left transition-colors ${
                    alert.type === "error"
                      ? "bg-destructive/5 hover:bg-destructive/10"
                      : alert.type === "warning"
                      ? "bg-warning/5 hover:bg-warning/10"
                      : "bg-primary/5 hover:bg-primary/10"
                  }`}
                >
                  <alert.icon
                    className={`w-4 h-4 flex-shrink-0 ${
                      alert.type === "error"
                        ? "text-destructive"
                        : alert.type === "warning"
                        ? "text-warning"
                        : "text-primary"
                    }`}
                  />
                  <span className="text-sm text-foreground">{alert.message}</span>
                </button>
              ))}
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Recent Conversations */}
          <div className="bg-card rounded-xl border border-border">
            <div className="flex items-center justify-between px-5 py-4 border-b border-border">
              <h2 className="font-semibold text-foreground flex items-center gap-2">
                <MessageSquare className="w-4 h-4 text-primary" />
                Recent Messages
              </h2>
              <Button variant="ghost" size="sm" onClick={() => navigate("/inbox")}>
                Open Inbox
              </Button>
            </div>
            <div className="divide-y divide-border">
              {recentConversations.map((convo, i) => (
                <div key={i} className="flex items-center gap-3 px-5 py-3 hover:bg-muted/50 transition-colors cursor-pointer">
                  <div className="w-9 h-9 rounded-full bg-primary/10 flex items-center justify-center flex-shrink-0">
                    <span className="text-sm font-semibold text-primary">{convo.name[0]}</span>
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2">
                      <p className="text-sm font-medium text-foreground">{convo.name}</p>
                      {convo.unread && <span className="w-2 h-2 rounded-full bg-primary" />}
                    </div>
                    <p className="text-xs text-muted-foreground truncate">{convo.message}</p>
                  </div>
                  <span className="text-xs text-muted-foreground">{convo.time}</span>
                </div>
              ))}
            </div>
          </div>

          {/* Forms & Completion */}
          <div className="bg-card rounded-xl border border-border">
            <div className="flex items-center justify-between px-5 py-4 border-b border-border">
              <h2 className="font-semibold text-foreground flex items-center gap-2">
                <FileText className="w-4 h-4 text-primary" />
                Form Completion
              </h2>
              <Button variant="ghost" size="sm" onClick={() => navigate("/forms")}>
                View all
              </Button>
            </div>
            <div className="p-5 space-y-4">
              {[
                { label: "Intake Forms", completed: 18, total: 24, color: "bg-primary" },
                { label: "Agreements", completed: 21, total: 24, color: "bg-accent" },
                { label: "Documents", completed: 12, total: 20, color: "bg-warning" },
              ].map((form, i) => (
                <div key={i}>
                  <div className="flex items-center justify-between text-sm mb-2">
                    <span className="text-foreground font-medium">{form.label}</span>
                    <span className="text-muted-foreground">
                      {form.completed}/{form.total}
                    </span>
                  </div>
                  <div className="h-2 rounded-full bg-muted overflow-hidden">
                    <div
                      className={`h-full rounded-full ${form.color} transition-all duration-500`}
                      style={{ width: `${(form.completed / form.total) * 100}%` }}
                    />
                  </div>
                </div>
              ))}

              <div className="grid grid-cols-3 gap-3 pt-4 border-t border-border mt-4">
                <div className="text-center">
                  <div className="flex items-center justify-center gap-1 text-success mb-1">
                    <CheckCircle2 className="w-4 h-4" />
                    <span className="text-lg font-bold">51</span>
                  </div>
                  <p className="text-xs text-muted-foreground">Completed</p>
                </div>
                <div className="text-center">
                  <div className="flex items-center justify-center gap-1 text-warning mb-1">
                    <Clock className="w-4 h-4" />
                    <span className="text-lg font-bold">6</span>
                  </div>
                  <p className="text-xs text-muted-foreground">Pending</p>
                </div>
                <div className="text-center">
                  <div className="flex items-center justify-center gap-1 text-destructive mb-1">
                    <XCircle className="w-4 h-4" />
                    <span className="text-lg font-bold">3</span>
                  </div>
                  <p className="text-xs text-muted-foreground">Overdue</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
