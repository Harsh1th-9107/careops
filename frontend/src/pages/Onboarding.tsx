import { useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Building2, Mail, Phone, FileText, Calendar, Package, Users, CheckCircle2, Zap, ArrowRight, ArrowLeft,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";

const steps = [
  { id: 1, title: "Workspace", icon: Building2, description: "Set up your business" },
  { id: 2, title: "Communication", icon: Mail, description: "Connect email & SMS" },
  { id: 3, title: "Contact Form", icon: FileText, description: "Create public form" },
  { id: 4, title: "Bookings", icon: Calendar, description: "Define services" },
  { id: 5, title: "Forms", icon: FileText, description: "Upload forms" },
  { id: 6, title: "Inventory", icon: Package, description: "Track resources" },
  { id: 7, title: "Team", icon: Users, description: "Invite staff" },
  { id: 8, title: "Activate", icon: Zap, description: "Go live" },
];

const Onboarding = () => {
  const [currentStep, setCurrentStep] = useState(1);
  const navigate = useNavigate();

  const canProceed = true; // simplified for prototype

  return (
    <div className="min-h-screen bg-background flex">
      {/* Sidebar Progress */}
      <div className="w-[280px] bg-sidebar border-r border-sidebar-border p-6 flex flex-col">
        <div className="flex items-center gap-3 mb-8">
          <div className="w-8 h-8 rounded-lg bg-primary flex items-center justify-center">
            <Zap className="w-4 h-4 text-primary-foreground" />
          </div>
          <span className="text-sidebar-primary-foreground font-bold text-lg">CareOps</span>
        </div>

        <div className="space-y-1 flex-1">
          {steps.map((step) => (
            <button
              key={step.id}
              onClick={() => step.id <= currentStep && setCurrentStep(step.id)}
              className={cn(
                "w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-all",
                currentStep === step.id
                  ? "bg-sidebar-accent text-sidebar-primary font-medium"
                  : step.id < currentStep
                  ? "text-sidebar-primary/70"
                  : "text-sidebar-foreground/40 cursor-default"
              )}
            >
              <div className={cn(
                "w-7 h-7 rounded-full flex items-center justify-center text-xs font-semibold flex-shrink-0 border-2",
                step.id < currentStep
                  ? "bg-primary border-primary text-primary-foreground"
                  : currentStep === step.id
                  ? "border-primary text-primary"
                  : "border-sidebar-border text-sidebar-foreground/40"
              )}>
                {step.id < currentStep ? <CheckCircle2 className="w-4 h-4" /> : step.id}
              </div>
              <div className="text-left">
                <p>{step.title}</p>
              </div>
            </button>
          ))}
        </div>

        <p className="text-xs text-sidebar-foreground/50">Step {currentStep} of {steps.length}</p>
      </div>

      {/* Main Content */}
      <div className="flex-1 flex flex-col">
        <div className="flex-1 flex items-center justify-center p-12">
          <div className="w-full max-w-lg page-enter" key={currentStep}>
            {currentStep === 1 && (
              <div className="space-y-6">
                <div>
                  <h1 className="text-3xl font-bold text-foreground">Create your workspace</h1>
                  <p className="text-muted-foreground mt-2">Let's set up your business on CareOps</p>
                </div>
                <div className="space-y-4">
                  <div><label className="text-sm font-medium text-foreground mb-1.5 block">Business Name</label><Input placeholder="Acme Health Services" /></div>
                  <div><label className="text-sm font-medium text-foreground mb-1.5 block">Address</label><Input placeholder="123 Main St, City, State" /></div>
                  <div className="grid grid-cols-2 gap-4">
                    <div><label className="text-sm font-medium text-foreground mb-1.5 block">Time Zone</label><Input placeholder="America/New_York" /></div>
                    <div><label className="text-sm font-medium text-foreground mb-1.5 block">Contact Email</label><Input placeholder="hello@business.com" /></div>
                  </div>
                </div>
              </div>
            )}

            {currentStep === 2 && (
              <div className="space-y-6">
                <div>
                  <h1 className="text-3xl font-bold text-foreground">Connect communication</h1>
                  <p className="text-muted-foreground mt-2">Set up email and SMS for customer communication</p>
                </div>
                <div className="space-y-4">
                  <div className="bg-card rounded-xl border border-border p-5 flex items-center justify-between">
                    <div className="flex items-center gap-4">
                      <div className="w-10 h-10 rounded-lg bg-primary/10 flex items-center justify-center"><Mail className="w-5 h-5 text-primary" /></div>
                      <div><p className="text-sm font-semibold text-foreground">Email (SMTP)</p><p className="text-xs text-muted-foreground">Send confirmations and alerts</p></div>
                    </div>
                    <Button size="sm">Connect</Button>
                  </div>
                  <div className="bg-card rounded-xl border border-border p-5 flex items-center justify-between">
                    <div className="flex items-center gap-4">
                      <div className="w-10 h-10 rounded-lg bg-accent/10 flex items-center justify-center"><Phone className="w-5 h-5 text-accent" /></div>
                      <div><p className="text-sm font-semibold text-foreground">SMS (Twilio)</p><p className="text-xs text-muted-foreground">Send reminders via text</p></div>
                    </div>
                    <Button size="sm" variant="outline">Connect</Button>
                  </div>
                </div>
                <p className="text-xs text-muted-foreground">At least one channel is required to proceed.</p>
              </div>
            )}

            {currentStep === 3 && (
              <div className="space-y-6">
                <div>
                  <h1 className="text-3xl font-bold text-foreground">Create contact form</h1>
                  <p className="text-muted-foreground mt-2">Set up a public form for customer inquiries</p>
                </div>
                <div className="bg-card rounded-xl border border-border p-6 space-y-4">
                  <p className="text-sm text-muted-foreground">Your contact form will include:</p>
                  {["Full Name", "Email Address", "Phone Number (optional)", "Message"].map((f) => (
                    <div key={f} className="flex items-center gap-3 px-3 py-2 bg-muted/50 rounded-lg">
                      <CheckCircle2 className="w-4 h-4 text-success" />
                      <span className="text-sm text-foreground">{f}</span>
                    </div>
                  ))}
                  <p className="text-xs text-muted-foreground mt-2">When submitted, a contact will be created and a welcome message sent automatically.</p>
                </div>
              </div>
            )}

            {currentStep === 4 && (
              <div className="space-y-6">
                <div>
                  <h1 className="text-3xl font-bold text-foreground">Set up bookings</h1>
                  <p className="text-muted-foreground mt-2">Define your services and availability</p>
                </div>
                <div className="space-y-4">
                  <div><label className="text-sm font-medium text-foreground mb-1.5 block">Service Name</label><Input placeholder="Initial Consultation" /></div>
                  <div className="grid grid-cols-2 gap-4">
                    <div><label className="text-sm font-medium text-foreground mb-1.5 block">Duration</label><Input placeholder="60 minutes" /></div>
                    <div><label className="text-sm font-medium text-foreground mb-1.5 block">Location</label><Input placeholder="Office A / Virtual" /></div>
                  </div>
                  <div><label className="text-sm font-medium text-foreground mb-1.5 block">Available Days</label>
                    <div className="flex gap-2">
                      {["Mon", "Tue", "Wed", "Thu", "Fri"].map((d) => (
                        <button key={d} className="px-3 py-2 rounded-lg bg-primary/10 text-primary text-sm font-medium">{d}</button>
                      ))}
                      {["Sat", "Sun"].map((d) => (
                        <button key={d} className="px-3 py-2 rounded-lg bg-muted text-muted-foreground text-sm font-medium">{d}</button>
                      ))}
                    </div>
                  </div>
                  <div className="grid grid-cols-2 gap-4">
                    <div><label className="text-sm font-medium text-foreground mb-1.5 block">Start Time</label><Input placeholder="9:00 AM" /></div>
                    <div><label className="text-sm font-medium text-foreground mb-1.5 block">End Time</label><Input placeholder="5:00 PM" /></div>
                  </div>
                </div>
              </div>
            )}

            {currentStep === 5 && (
              <div className="space-y-6">
                <div>
                  <h1 className="text-3xl font-bold text-foreground">Set up forms</h1>
                  <p className="text-muted-foreground mt-2">Upload forms that will be sent after booking</p>
                </div>
                <div className="space-y-3">
                  {["Intake Form", "Service Agreement", "Supporting Documents"].map((f) => (
                    <div key={f} className="bg-card rounded-xl border border-border border-dashed p-5 flex items-center justify-between">
                      <div className="flex items-center gap-3">
                        <FileText className="w-5 h-5 text-muted-foreground" />
                        <span className="text-sm font-medium text-foreground">{f}</span>
                      </div>
                      <Button variant="outline" size="sm">Upload</Button>
                    </div>
                  ))}
                </div>
                <p className="text-xs text-muted-foreground">Forms will be sent automatically when a booking is created.</p>
              </div>
            )}

            {currentStep === 6 && (
              <div className="space-y-6">
                <div>
                  <h1 className="text-3xl font-bold text-foreground">Track inventory</h1>
                  <p className="text-muted-foreground mt-2">Define items and set low-stock alerts</p>
                </div>
                <div className="space-y-4">
                  <div><label className="text-sm font-medium text-foreground mb-1.5 block">Item Name</label><Input placeholder="Assessment Kits" /></div>
                  <div className="grid grid-cols-2 gap-4">
                    <div><label className="text-sm font-medium text-foreground mb-1.5 block">Current Quantity</label><Input placeholder="25" type="number" /></div>
                    <div><label className="text-sm font-medium text-foreground mb-1.5 block">Low-Stock Threshold</label><Input placeholder="5" type="number" /></div>
                  </div>
                </div>
              </div>
            )}

            {currentStep === 7 && (
              <div className="space-y-6">
                <div>
                  <h1 className="text-3xl font-bold text-foreground">Invite your team</h1>
                  <p className="text-muted-foreground mt-2">Add staff members and set permissions</p>
                </div>
                <div className="space-y-4">
                  <div><label className="text-sm font-medium text-foreground mb-1.5 block">Email Address</label><Input placeholder="staff@business.com" /></div>
                  <div>
                    <label className="text-sm font-medium text-foreground mb-1.5 block">Permissions</label>
                    <div className="grid grid-cols-2 gap-2">
                      {["Inbox", "Bookings", "Forms", "Inventory"].map((p) => (
                        <label key={p} className="flex items-center gap-2 px-3 py-2 bg-muted/50 rounded-lg cursor-pointer">
                          <div className="w-4 h-4 rounded border-2 border-primary bg-primary flex items-center justify-center">
                            <CheckCircle2 className="w-3 h-3 text-primary-foreground" />
                          </div>
                          <span className="text-sm text-foreground">{p}</span>
                        </label>
                      ))}
                    </div>
                  </div>
                  <Button variant="outline" className="w-full">+ Add Another Member</Button>
                </div>
              </div>
            )}

            {currentStep === 8 && (
              <div className="space-y-6 text-center">
                <div className="w-16 h-16 rounded-2xl bg-success/10 flex items-center justify-center mx-auto">
                  <CheckCircle2 className="w-8 h-8 text-success" />
                </div>
                <div>
                  <h1 className="text-3xl font-bold text-foreground">Ready to activate!</h1>
                  <p className="text-muted-foreground mt-2">Your workspace is configured and ready to go live</p>
                </div>
                <div className="bg-card rounded-xl border border-border p-5 text-left space-y-3">
                  {[
                    { label: "Communication channel", ok: true },
                    { label: "Booking type defined", ok: true },
                    { label: "Availability set", ok: true },
                    { label: "Contact form created", ok: true },
                  ].map((c) => (
                    <div key={c.label} className="flex items-center gap-3">
                      <CheckCircle2 className="w-4 h-4 text-success" />
                      <span className="text-sm text-foreground">{c.label}</span>
                    </div>
                  ))}
                </div>
                <Button size="lg" className="w-full" onClick={() => navigate("/dashboard")}>
                  <Zap className="w-4 h-4 mr-2" />
                  Activate Workspace
                </Button>
              </div>
            )}
          </div>
        </div>

        {/* Navigation */}
        {currentStep < 8 && (
          <div className="px-12 py-6 border-t border-border flex items-center justify-between">
            <Button
              variant="ghost"
              onClick={() => setCurrentStep(Math.max(1, currentStep - 1))}
              disabled={currentStep === 1}
            >
              <ArrowLeft className="w-4 h-4 mr-2" />
              Back
            </Button>
            <Button onClick={() => setCurrentStep(Math.min(8, currentStep + 1))}>
              Continue
              <ArrowRight className="w-4 h-4 ml-2" />
            </Button>
          </div>
        )}
      </div>
    </div>
  );
};

export default Onboarding;
