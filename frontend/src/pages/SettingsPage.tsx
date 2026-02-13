import { useState } from "react";
import { Building2, Mail, Phone, Globe, Users, Bell, Plug, Shield } from "lucide-react";
import PageHeader from "@/components/layout/PageHeader";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";

const tabs = [
  { id: "general", label: "General", icon: Building2 },
  { id: "integrations", label: "Integrations", icon: Plug },
  { id: "team", label: "Team", icon: Users },
  { id: "notifications", label: "Notifications", icon: Bell },
];

const teamMembers = [
  { name: "John Smith", email: "john@careops.com", role: "Owner", status: "Active" },
  { name: "Jane Doe", email: "jane@careops.com", role: "Staff", status: "Active" },
  { name: "Alex Turner", email: "alex@careops.com", role: "Staff", status: "Invited" },
];

const integrations = [
  { name: "Email (SMTP)", description: "Send confirmations and alerts via email", connected: true, icon: Mail },
  { name: "SMS (Twilio)", description: "Send SMS reminders to customers", connected: true, icon: Phone },
  { name: "Google Calendar", description: "Sync bookings with Google Calendar", connected: false, icon: Globe },
  { name: "Webhooks", description: "Send events to external systems", connected: false, icon: Plug },
];

const SettingsPage = () => {
  const [activeTab, setActiveTab] = useState("general");

  return (
    <div className="page-enter">
      <PageHeader title="Settings" subtitle="Configure your workspace" />

      <div className="p-8">
        <div className="flex gap-8">
          {/* Tab Nav */}
          <div className="w-[200px] space-y-1 flex-shrink-0">
            {tabs.map((tab) => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={cn(
                  "w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors",
                  activeTab === tab.id
                    ? "bg-primary/10 text-primary"
                    : "text-muted-foreground hover:bg-muted hover:text-foreground"
                )}
              >
                <tab.icon className="w-4 h-4" />
                {tab.label}
              </button>
            ))}
          </div>

          {/* Content */}
          <div className="flex-1 max-w-2xl">
            {activeTab === "general" && (
              <div className="space-y-6">
                <div className="bg-card rounded-xl border border-border p-6">
                  <h2 className="text-lg font-semibold text-foreground mb-4">Business Information</h2>
                  <div className="space-y-4">
                    <div>
                      <label className="text-sm font-medium text-foreground mb-1.5 block">Business Name</label>
                      <Input defaultValue="CareOps Health Services" />
                    </div>
                    <div>
                      <label className="text-sm font-medium text-foreground mb-1.5 block">Address</label>
                      <Input defaultValue="123 Main St, Suite 100, San Francisco, CA 94102" />
                    </div>
                    <div className="grid grid-cols-2 gap-4">
                      <div>
                        <label className="text-sm font-medium text-foreground mb-1.5 block">Time Zone</label>
                        <Input defaultValue="America/Los_Angeles (PST)" />
                      </div>
                      <div>
                        <label className="text-sm font-medium text-foreground mb-1.5 block">Contact Email</label>
                        <Input defaultValue="hello@careops.com" />
                      </div>
                    </div>
                    <Button>Save Changes</Button>
                  </div>
                </div>
              </div>
            )}

            {activeTab === "integrations" && (
              <div className="space-y-4">
                {integrations.map((int) => (
                  <div key={int.name} className="bg-card rounded-xl border border-border p-5 flex items-center justify-between">
                    <div className="flex items-center gap-4">
                      <div className="w-10 h-10 rounded-lg bg-muted flex items-center justify-center">
                        <int.icon className="w-5 h-5 text-muted-foreground" />
                      </div>
                      <div>
                        <p className="text-sm font-semibold text-foreground">{int.name}</p>
                        <p className="text-xs text-muted-foreground">{int.description}</p>
                      </div>
                    </div>
                    <Button variant={int.connected ? "outline" : "default"} size="sm">
                      {int.connected ? "Connected" : "Connect"}
                    </Button>
                  </div>
                ))}
              </div>
            )}

            {activeTab === "team" && (
              <div className="bg-card rounded-xl border border-border overflow-hidden">
                <div className="flex items-center justify-between px-5 py-4 border-b border-border">
                  <h2 className="font-semibold text-foreground">Team Members</h2>
                  <Button size="sm"><Users className="w-4 h-4 mr-2" />Invite</Button>
                </div>
                {teamMembers.map((member) => (
                  <div key={member.email} className="flex items-center justify-between px-5 py-4 border-b border-border/50">
                    <div className="flex items-center gap-3">
                      <div className="w-9 h-9 rounded-full bg-primary/10 flex items-center justify-center">
                        <span className="text-sm font-semibold text-primary">{member.name[0]}</span>
                      </div>
                      <div>
                        <p className="text-sm font-medium text-foreground">{member.name}</p>
                        <p className="text-xs text-muted-foreground">{member.email}</p>
                      </div>
                    </div>
                    <div className="flex items-center gap-3">
                      <span className={cn("text-xs font-medium px-2 py-0.5 rounded-full",
                        member.role === "Owner" ? "bg-primary/10 text-primary" : "bg-muted text-muted-foreground"
                      )}>{member.role}</span>
                      <span className={cn("text-xs",
                        member.status === "Active" ? "text-success" : "text-warning"
                      )}>{member.status}</span>
                    </div>
                  </div>
                ))}
              </div>
            )}

            {activeTab === "notifications" && (
              <div className="bg-card rounded-xl border border-border p-6 space-y-5">
                <h2 className="text-lg font-semibold text-foreground">Notification Preferences</h2>
                {[
                  { label: "New booking notifications", desc: "Get notified when a new booking is created" },
                  { label: "Form completion alerts", desc: "Alert when a form is completed or overdue" },
                  { label: "Inventory alerts", desc: "Notify when items are below threshold" },
                  { label: "New message alerts", desc: "Alert when a new customer message arrives" },
                ].map((n) => (
                  <div key={n.label} className="flex items-center justify-between py-2">
                    <div>
                      <p className="text-sm font-medium text-foreground">{n.label}</p>
                      <p className="text-xs text-muted-foreground">{n.desc}</p>
                    </div>
                    <div className="w-10 h-6 rounded-full bg-primary cursor-pointer relative">
                      <div className="absolute right-0.5 top-0.5 w-5 h-5 rounded-full bg-primary-foreground transition-all" />
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default SettingsPage;
