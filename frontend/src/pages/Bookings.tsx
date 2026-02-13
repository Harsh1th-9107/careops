import { useState } from "react";
import { Calendar, Clock, MapPin, User, Plus, Filter, ChevronLeft, ChevronRight, CheckCircle2, XCircle, AlertCircle } from "lucide-react";
import PageHeader from "@/components/layout/PageHeader";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

type BookingStatus = "confirmed" | "pending" | "completed" | "no-show" | "cancelled";

interface Booking {
  id: number;
  client: string;
  service: string;
  date: string;
  time: string;
  duration: string;
  location: string;
  status: BookingStatus;
}

const bookings: Booking[] = [
  { id: 1, client: "Sarah Johnson", service: "Initial Consultation", date: "Today", time: "9:00 AM", duration: "60 min", location: "Office A", status: "confirmed" },
  { id: 2, client: "Mike Peters", service: "Follow-up Session", date: "Today", time: "10:30 AM", duration: "45 min", location: "Virtual", status: "confirmed" },
  { id: 3, client: "Emma Wilson", service: "Assessment", date: "Today", time: "1:00 PM", duration: "90 min", location: "Office B", status: "pending" },
  { id: 4, client: "James Brown", service: "Intake Meeting", date: "Today", time: "3:00 PM", duration: "60 min", location: "Office A", status: "confirmed" },
  { id: 5, client: "Lisa Chen", service: "Review Session", date: "Today", time: "4:30 PM", duration: "30 min", location: "Virtual", status: "pending" },
  { id: 6, client: "Tom Harris", service: "Initial Consultation", date: "Tomorrow", time: "9:00 AM", duration: "60 min", location: "Office A", status: "confirmed" },
  { id: 7, client: "Amy Lee", service: "Follow-up", date: "Tomorrow", time: "11:00 AM", duration: "45 min", location: "Virtual", status: "confirmed" },
  { id: 8, client: "Robert Davis", service: "Assessment", date: "Feb 14", time: "2:00 PM", duration: "90 min", location: "Office B", status: "pending" },
];

const statusConfig: Record<BookingStatus, { label: string; className: string; icon: typeof CheckCircle2 }> = {
  confirmed: { label: "Confirmed", className: "bg-success/10 text-success", icon: CheckCircle2 },
  pending: { label: "Pending", className: "bg-warning/10 text-warning", icon: AlertCircle },
  completed: { label: "Completed", className: "bg-primary/10 text-primary", icon: CheckCircle2 },
  "no-show": { label: "No Show", className: "bg-destructive/10 text-destructive", icon: XCircle },
  cancelled: { label: "Cancelled", className: "bg-muted text-muted-foreground", icon: XCircle },
};

const Bookings = () => {
  const [filter, setFilter] = useState<"all" | BookingStatus>("all");

  const filtered = filter === "all" ? bookings : bookings.filter((b) => b.status === filter);

  return (
    <div className="page-enter">
      <PageHeader
        title="Bookings"
        subtitle="Manage appointments and schedule"
        actions={
          <Button size="sm">
            <Plus className="w-4 h-4 mr-2" />
            New Booking
          </Button>
        }
      />

      <div className="p-8">
        {/* Filters */}
        <div className="flex items-center gap-2 mb-6">
          {(["all", "confirmed", "pending", "completed", "no-show"] as const).map((f) => (
            <Button
              key={f}
              variant={filter === f ? "default" : "outline"}
              size="sm"
              onClick={() => setFilter(f)}
              className="capitalize"
            >
              {f === "all" ? "All Bookings" : f.replace("-", " ")}
            </Button>
          ))}
        </div>

        {/* Bookings Table */}
        <div className="bg-card rounded-xl border border-border overflow-hidden">
          <div className="grid grid-cols-[1fr_1fr_120px_100px_100px_120px_120px] gap-4 px-5 py-3 bg-muted/50 border-b border-border text-xs font-medium text-muted-foreground uppercase tracking-wider">
            <span>Client</span>
            <span>Service</span>
            <span>Date</span>
            <span>Time</span>
            <span>Duration</span>
            <span>Location</span>
            <span>Status</span>
          </div>
          {filtered.map((booking) => {
            const status = statusConfig[booking.status];
            return (
              <div
                key={booking.id}
                className="grid grid-cols-[1fr_1fr_120px_100px_100px_120px_120px] gap-4 px-5 py-4 border-b border-border/50 hover:bg-muted/30 transition-colors items-center cursor-pointer"
              >
                <div className="flex items-center gap-3">
                  <div className="w-8 h-8 rounded-full bg-primary/10 flex items-center justify-center">
                    <span className="text-xs font-semibold text-primary">{booking.client[0]}</span>
                  </div>
                  <span className="text-sm font-medium text-foreground">{booking.client}</span>
                </div>
                <span className="text-sm text-muted-foreground">{booking.service}</span>
                <span className="text-sm text-foreground">{booking.date}</span>
                <span className="text-sm font-mono text-muted-foreground">{booking.time}</span>
                <span className="text-sm text-muted-foreground">{booking.duration}</span>
                <div className="flex items-center gap-1 text-sm text-muted-foreground">
                  <MapPin className="w-3 h-3" />
                  {booking.location}
                </div>
                <span className={cn("text-xs font-medium px-2.5 py-1 rounded-full inline-flex items-center gap-1 w-fit", status.className)}>
                  <status.icon className="w-3 h-3" />
                  {status.label}
                </span>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};

export default Bookings;
