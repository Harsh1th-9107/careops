import { Package, AlertTriangle, Plus, TrendingDown, Search, ArrowUpDown } from "lucide-react";
import PageHeader from "@/components/layout/PageHeader";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { useState } from "react";
import { cn } from "@/lib/utils";

const inventoryItems = [
  { id: 1, name: "Intake Forms (Printed)", category: "Supplies", quantity: 45, threshold: 20, usage: "~5/day", status: "ok" as const },
  { id: 2, name: "Assessment Kits", category: "Equipment", quantity: 8, threshold: 5, usage: "~2/day", status: "ok" as const },
  { id: 3, name: "Consent Form Packs", category: "Supplies", quantity: 12, threshold: 15, usage: "~3/day", status: "low" as const },
  { id: 4, name: "Sanitization Kits", category: "Supplies", quantity: 3, threshold: 10, usage: "~4/day", status: "critical" as const },
  { id: 5, name: "Welcome Packets", category: "Materials", quantity: 28, threshold: 10, usage: "~2/day", status: "ok" as const },
  { id: 6, name: "ID Badge Blanks", category: "Supplies", quantity: 5, threshold: 10, usage: "~1/day", status: "low" as const },
  { id: 7, name: "First Aid Kits", category: "Equipment", quantity: 6, threshold: 3, usage: "~0.5/day", status: "ok" as const },
  { id: 8, name: "Office Supplies Bundle", category: "Supplies", quantity: 2, threshold: 5, usage: "~1/day", status: "critical" as const },
];

const Inventory = () => {
  const [search, setSearch] = useState("");

  const filtered = inventoryItems.filter((item) =>
    item.name.toLowerCase().includes(search.toLowerCase())
  );

  const criticalCount = inventoryItems.filter((i) => i.status === "critical").length;
  const lowCount = inventoryItems.filter((i) => i.status === "low").length;

  return (
    <div className="page-enter">
      <PageHeader
        title="Inventory"
        subtitle="Track resources and supplies"
        actions={<Button size="sm"><Plus className="w-4 h-4 mr-2" />Add Item</Button>}
      />

      <div className="p-8 space-y-6">
        {/* Alert Banner */}
        {(criticalCount > 0 || lowCount > 0) && (
          <div className="bg-destructive/5 border border-destructive/20 rounded-xl p-4 flex items-center gap-3">
            <AlertTriangle className="w-5 h-5 text-destructive flex-shrink-0" />
            <div>
              <p className="text-sm font-medium text-foreground">
                {criticalCount} critical and {lowCount} low stock items need attention
              </p>
              <p className="text-xs text-muted-foreground mt-0.5">Items below threshold will trigger automatic alerts</p>
            </div>
          </div>
        )}

        {/* Stats */}
        <div className="grid grid-cols-4 gap-4">
          {[
            { label: "Total Items", value: inventoryItems.length, icon: Package, color: "text-primary" },
            { label: "OK", value: inventoryItems.filter(i => i.status === "ok").length, icon: Package, color: "text-success" },
            { label: "Low Stock", value: lowCount, icon: TrendingDown, color: "text-warning" },
            { label: "Critical", value: criticalCount, icon: AlertTriangle, color: "text-destructive" },
          ].map((s) => (
            <div key={s.label} className="stat-card">
              <s.icon className={cn("w-5 h-5 mb-2", s.color)} />
              <p className="text-2xl font-bold text-foreground">{s.value}</p>
              <p className="text-sm text-muted-foreground">{s.label}</p>
            </div>
          ))}
        </div>

        {/* Search */}
        <div className="relative max-w-sm">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
          <Input placeholder="Search inventory..." value={search} onChange={(e) => setSearch(e.target.value)} className="pl-9" />
        </div>

        {/* Table */}
        <div className="bg-card rounded-xl border border-border overflow-hidden">
          <div className="grid grid-cols-[1fr_120px_80px_80px_100px_80px] gap-4 px-5 py-3 bg-muted/50 border-b border-border text-xs font-medium text-muted-foreground uppercase tracking-wider">
            <span>Item</span><span>Category</span><span>Qty</span><span>Threshold</span><span>Usage</span><span>Status</span>
          </div>
          {filtered.map((item) => (
            <div key={item.id} className="grid grid-cols-[1fr_120px_80px_80px_100px_80px] gap-4 px-5 py-4 border-b border-border/50 hover:bg-muted/30 transition-colors items-center">
              <div className="flex items-center gap-3">
                <div className={cn(
                  "w-8 h-8 rounded-lg flex items-center justify-center",
                  item.status === "critical" ? "bg-destructive/10" : item.status === "low" ? "bg-warning/10" : "bg-muted"
                )}>
                  <Package className={cn(
                    "w-4 h-4",
                    item.status === "critical" ? "text-destructive" : item.status === "low" ? "text-warning" : "text-muted-foreground"
                  )} />
                </div>
                <span className="text-sm font-medium text-foreground">{item.name}</span>
              </div>
              <span className="text-sm text-muted-foreground">{item.category}</span>
              <span className={cn("text-sm font-semibold", item.status === "critical" ? "text-destructive" : item.status === "low" ? "text-warning" : "text-foreground")}>{item.quantity}</span>
              <span className="text-sm text-muted-foreground">{item.threshold}</span>
              <span className="text-sm font-mono text-muted-foreground">{item.usage}</span>
              <span className={cn("text-xs font-medium px-2 py-0.5 rounded-full w-fit",
                item.status === "ok" ? "bg-success/10 text-success" :
                item.status === "low" ? "bg-warning/10 text-warning" :
                "bg-destructive/10 text-destructive"
              )}>
                {item.status === "ok" ? "OK" : item.status === "low" ? "Low" : "Critical"}
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default Inventory;
