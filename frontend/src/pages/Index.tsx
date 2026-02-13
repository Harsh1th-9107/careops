import { useNavigate } from "react-router-dom";
import { Zap, ArrowRight, BarChart3, MessageSquare, Calendar, Package, Shield, Users } from "lucide-react";
import { Button } from "@/components/ui/button";

const features = [
  { icon: BarChart3, title: "Real-time Dashboard", desc: "See everything happening in your business at a glance" },
  { icon: MessageSquare, title: "Unified Inbox", desc: "All customer communication in one place" },
  { icon: Calendar, title: "Smart Bookings", desc: "Automated scheduling with reminders and follow-ups" },
  { icon: Package, title: "Inventory Alerts", desc: "Never run out of critical supplies again" },
  { icon: Shield, title: "Form Tracking", desc: "Automated forms that track completion status" },
  { icon: Users, title: "Team Management", desc: "Staff roles and permissions built in" },
];

const Index = () => {
  const navigate = useNavigate();

  return (
    <div className="min-h-screen bg-background">
      {/* Nav */}
      <nav className="flex items-center justify-between px-8 py-4 border-b border-border">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-primary flex items-center justify-center">
            <Zap className="w-4 h-4 text-primary-foreground" />
          </div>
          <span className="font-bold text-lg text-foreground">CareOps</span>
        </div>
        <div className="flex items-center gap-3">
          <Button variant="ghost" onClick={() => navigate("/login")}>Sign In</Button>
          <Button onClick={() => navigate("/onboarding")}>Get Started</Button>
        </div>
      </nav>

      {/* Hero */}
      <section className="px-8 py-24 max-w-4xl mx-auto text-center">
        <div className="inline-flex items-center gap-2 bg-primary/10 text-primary text-sm font-medium px-4 py-1.5 rounded-full mb-6">
          <Zap className="w-3.5 h-3.5" />
          Unified Operations Platform
        </div>
        <h1 className="text-5xl md:text-6xl font-bold text-foreground leading-tight tracking-tight">
          One platform to run
          <br />
          <span className="text-primary">your entire business</span>
        </h1>
        <p className="text-lg text-muted-foreground mt-6 max-w-2xl mx-auto leading-relaxed">
          Stop juggling disconnected tools. CareOps brings leads, bookings, communication, forms, and inventory into one clear operational system.
        </p>
        <div className="flex items-center justify-center gap-4 mt-10">
          <Button size="lg" onClick={() => navigate("/onboarding")}>
            Start Free Setup
            <ArrowRight className="w-4 h-4 ml-2" />
          </Button>
          <Button size="lg" variant="outline" onClick={() => navigate("/dashboard")}>
            View Demo
          </Button>
        </div>
      </section>

      {/* Features */}
      <section className="px-8 py-20 border-t border-border bg-muted/30">
        <div className="max-w-5xl mx-auto">
          <h2 className="text-3xl font-bold text-foreground text-center mb-12">Everything you need, nothing you don't</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {features.map((f) => (
              <div key={f.title} className="bg-card rounded-xl border border-border p-6 hover:shadow-md transition-all hover:-translate-y-0.5">
                <div className="w-10 h-10 rounded-lg bg-primary/10 flex items-center justify-center mb-4">
                  <f.icon className="w-5 h-5 text-primary" />
                </div>
                <h3 className="text-base font-semibold text-foreground mb-2">{f.title}</h3>
                <p className="text-sm text-muted-foreground leading-relaxed">{f.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="px-8 py-20">
        <div className="max-w-2xl mx-auto text-center">
          <h2 className="text-3xl font-bold text-foreground mb-4">Ready to simplify your operations?</h2>
          <p className="text-muted-foreground mb-8">Set up in minutes. No credit card required.</p>
          <Button size="lg" onClick={() => navigate("/onboarding")}>
            Get Started Now
            <ArrowRight className="w-4 h-4 ml-2" />
          </Button>
        </div>
      </section>

      {/* Footer */}
      <footer className="px-8 py-6 border-t border-border text-center">
        <p className="text-sm text-muted-foreground">© 2026 CareOps. Built for service businesses.</p>
      </footer>
    </div>
  );
};

export default Index;
