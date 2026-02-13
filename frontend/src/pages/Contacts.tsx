import { Search, Plus, Mail, Phone, MoreHorizontal, Filter } from "lucide-react";
import PageHeader from "@/components/layout/PageHeader";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { useState } from "react";

const contacts = [
  { id: 1, name: "Sarah Johnson", email: "sarah@example.com", phone: "+1 555-0101", status: "Active", bookings: 3, lastContact: "2m ago" },
  { id: 2, name: "Mike Peters", email: "mike@example.com", phone: "+1 555-0102", status: "Active", bookings: 5, lastContact: "15m ago" },
  { id: 3, name: "Emma Wilson", email: "emma@example.com", phone: "+1 555-0103", status: "New", bookings: 1, lastContact: "1h ago" },
  { id: 4, name: "David Kim", email: "david@example.com", phone: "+1 555-0104", status: "Active", bookings: 8, lastContact: "3h ago" },
  { id: 5, name: "Lisa Chen", email: "lisa@example.com", phone: "+1 555-0105", status: "Inactive", bookings: 2, lastContact: "2d ago" },
  { id: 6, name: "Tom Harris", email: "tom@example.com", phone: "+1 555-0106", status: "New", bookings: 0, lastContact: "1d ago" },
  { id: 7, name: "Amy Lee", email: "amy@example.com", phone: "+1 555-0107", status: "Active", bookings: 12, lastContact: "5h ago" },
  { id: 8, name: "Robert Davis", email: "robert@example.com", phone: "+1 555-0108", status: "Active", bookings: 6, lastContact: "1d ago" },
];

const Contacts = () => {
  const [search, setSearch] = useState("");
  const filtered = contacts.filter((c) =>
    c.name.toLowerCase().includes(search.toLowerCase()) || c.email.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div className="page-enter">
      <PageHeader
        title="Contacts"
        subtitle="Manage your customer database"
        actions={
          <Button size="sm">
            <Plus className="w-4 h-4 mr-2" />
            Add Contact
          </Button>
        }
      />

      <div className="p-8">
        <div className="flex items-center gap-3 mb-6">
          <div className="relative flex-1 max-w-sm">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
            <Input placeholder="Search contacts..." value={search} onChange={(e) => setSearch(e.target.value)} className="pl-9" />
          </div>
          <Button variant="outline" size="sm"><Filter className="w-4 h-4 mr-2" />Filter</Button>
        </div>

        <div className="bg-card rounded-xl border border-border overflow-hidden">
          <div className="grid grid-cols-[1fr_1fr_140px_80px_100px_100px_40px] gap-4 px-5 py-3 bg-muted/50 border-b border-border text-xs font-medium text-muted-foreground uppercase tracking-wider">
            <span>Name</span><span>Email</span><span>Phone</span><span>Status</span><span>Bookings</span><span>Last Contact</span><span></span>
          </div>
          {filtered.map((contact) => (
            <div key={contact.id} className="grid grid-cols-[1fr_1fr_140px_80px_100px_100px_40px] gap-4 px-5 py-4 border-b border-border/50 hover:bg-muted/30 transition-colors items-center">
              <div className="flex items-center gap-3">
                <div className="w-8 h-8 rounded-full bg-primary/10 flex items-center justify-center">
                  <span className="text-xs font-semibold text-primary">{contact.name[0]}</span>
                </div>
                <span className="text-sm font-medium text-foreground">{contact.name}</span>
              </div>
              <span className="text-sm text-muted-foreground">{contact.email}</span>
              <span className="text-sm font-mono text-muted-foreground">{contact.phone}</span>
              <span className={`text-xs font-medium px-2 py-0.5 rounded-full ${
                contact.status === "Active" ? "bg-success/10 text-success" :
                contact.status === "New" ? "bg-primary/10 text-primary" :
                "bg-muted text-muted-foreground"
              }`}>{contact.status}</span>
              <span className="text-sm text-muted-foreground">{contact.bookings}</span>
              <span className="text-sm text-muted-foreground">{contact.lastContact}</span>
              <Button variant="ghost" size="icon" className="w-8 h-8"><MoreHorizontal className="w-4 h-4" /></Button>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default Contacts;
