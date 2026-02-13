import { FileText, CheckCircle2, Clock, XCircle, Plus, ExternalLink, Send } from "lucide-react";
import PageHeader from "@/components/layout/PageHeader";
import { Button } from "@/components/ui/button";

const formTemplates = [
  { id: 1, name: "Client Intake Form", type: "Intake", fields: 12, linkedServices: 3 },
  { id: 2, name: "Service Agreement", type: "Agreement", fields: 8, linkedServices: 5 },
  { id: 3, name: "Medical History", type: "Document", fields: 15, linkedServices: 2 },
  { id: 4, name: "Consent Form", type: "Agreement", fields: 5, linkedServices: 5 },
];

const pendingForms = [
  { id: 1, client: "Emma Wilson", form: "Client Intake Form", sentDate: "Feb 9", dueDate: "Feb 12", status: "pending" as const },
  { id: 2, client: "David Kim", form: "Service Agreement", sentDate: "Feb 8", dueDate: "Feb 11", status: "overdue" as const },
  { id: 3, client: "Tom Harris", form: "Consent Form", sentDate: "Feb 10", dueDate: "Feb 13", status: "pending" as const },
  { id: 4, client: "Lisa Chen", form: "Medical History", sentDate: "Feb 7", dueDate: "Feb 10", status: "overdue" as const },
  { id: 5, client: "Sarah Johnson", form: "Client Intake Form", sentDate: "Feb 10", dueDate: "Feb 13", status: "completed" as const },
  { id: 6, client: "Mike Peters", form: "Service Agreement", sentDate: "Feb 9", dueDate: "Feb 12", status: "completed" as const },
];

const Forms = () => {
  return (
    <div className="page-enter">
      <PageHeader
        title="Forms"
        subtitle="Manage intake forms, agreements, and documents"
        actions={<Button size="sm"><Plus className="w-4 h-4 mr-2" />Create Form</Button>}
      />

      <div className="p-8 space-y-8">
        {/* Stats */}
        <div className="grid grid-cols-3 gap-4">
          {[
            { label: "Completed", value: 51, icon: CheckCircle2, color: "text-success" },
            { label: "Pending", value: 6, icon: Clock, color: "text-warning" },
            { label: "Overdue", value: 3, icon: XCircle, color: "text-destructive" },
          ].map((s) => (
            <div key={s.label} className="stat-card flex items-center gap-4">
              <div className={`w-10 h-10 rounded-lg bg-muted flex items-center justify-center ${s.color}`}>
                <s.icon className="w-5 h-5" />
              </div>
              <div>
                <p className="text-2xl font-bold text-foreground">{s.value}</p>
                <p className="text-sm text-muted-foreground">{s.label}</p>
              </div>
            </div>
          ))}
        </div>

        {/* Form Templates */}
        <div>
          <h2 className="text-lg font-semibold text-foreground mb-4">Form Templates</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            {formTemplates.map((form) => (
              <div key={form.id} className="bg-card rounded-xl border border-border p-5 hover:shadow-md transition-all">
                <div className="w-10 h-10 rounded-lg bg-primary/10 flex items-center justify-center mb-3">
                  <FileText className="w-5 h-5 text-primary" />
                </div>
                <h3 className="text-sm font-semibold text-foreground">{form.name}</h3>
                <p className="text-xs text-muted-foreground mt-1">{form.fields} fields · {form.linkedServices} services</p>
                <div className="flex items-center gap-2 mt-4">
                  <Button variant="outline" size="sm" className="flex-1"><ExternalLink className="w-3 h-3 mr-1" />Preview</Button>
                  <Button size="sm" className="flex-1"><Send className="w-3 h-3 mr-1" />Send</Button>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Pending Forms */}
        <div>
          <h2 className="text-lg font-semibold text-foreground mb-4">Form Submissions</h2>
          <div className="bg-card rounded-xl border border-border overflow-hidden">
            <div className="grid grid-cols-[1fr_1fr_100px_100px_100px] gap-4 px-5 py-3 bg-muted/50 border-b border-border text-xs font-medium text-muted-foreground uppercase tracking-wider">
              <span>Client</span><span>Form</span><span>Sent</span><span>Due</span><span>Status</span>
            </div>
            {pendingForms.map((pf) => (
              <div key={pf.id} className="grid grid-cols-[1fr_1fr_100px_100px_100px] gap-4 px-5 py-4 border-b border-border/50 hover:bg-muted/30 transition-colors items-center">
                <div className="flex items-center gap-3">
                  <div className="w-8 h-8 rounded-full bg-primary/10 flex items-center justify-center">
                    <span className="text-xs font-semibold text-primary">{pf.client[0]}</span>
                  </div>
                  <span className="text-sm font-medium text-foreground">{pf.client}</span>
                </div>
                <span className="text-sm text-muted-foreground">{pf.form}</span>
                <span className="text-sm text-muted-foreground">{pf.sentDate}</span>
                <span className="text-sm text-muted-foreground">{pf.dueDate}</span>
                <span className={`text-xs font-medium px-2.5 py-1 rounded-full w-fit ${
                  pf.status === "completed" ? "bg-success/10 text-success" :
                  pf.status === "overdue" ? "bg-destructive/10 text-destructive" :
                  "bg-warning/10 text-warning"
                }`}>
                  {pf.status.charAt(0).toUpperCase() + pf.status.slice(1)}
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};

export default Forms;
