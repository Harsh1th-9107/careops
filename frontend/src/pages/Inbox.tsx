import { useState } from "react";
import { Search, Send, Paperclip, MoreVertical, Phone, Mail, Star, Sparkles, Loader2 } from "lucide-react";
import PageHeader from "@/components/layout/PageHeader";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";
import { useToast } from "@/hooks/use-toast";

const conversations = [
  { id: 1, name: "Sarah Johnson", email: "sarah@example.com", lastMessage: "Thanks for the confirmation! I'll be there on time.", time: "2m ago", unread: true, channel: "email" },
  { id: 2, name: "Mike Peters", email: "mike@example.com", lastMessage: "Can I reschedule to Thursday?", time: "15m ago", unread: true, channel: "sms" },
  { id: 3, name: "Emma Wilson", email: "emma@example.com", lastMessage: "I've completed the intake form", time: "1h ago", unread: false, channel: "email" },
  { id: 4, name: "David Kim", email: "david@example.com", lastMessage: "What documents do I need to bring?", time: "3h ago", unread: false, channel: "sms" },
  { id: 5, name: "Lisa Chen", email: "lisa@example.com", lastMessage: "Thank you so much for your help!", time: "5h ago", unread: false, channel: "email" },
  { id: 6, name: "Tom Harris", email: "tom@example.com", lastMessage: "Is there availability next week?", time: "1d ago", unread: false, channel: "email" },
];

const messagesData = [
  { id: 1, sender: "Sarah Johnson", content: "Hi, I wanted to confirm my appointment for tomorrow at 9 AM.", time: "10:15 AM", incoming: true },
  { id: 2, sender: "You", content: "Hi Sarah! Yes, your appointment is confirmed for tomorrow at 9:00 AM. Please remember to bring your ID and insurance card.", time: "10:20 AM", incoming: false },
  { id: 3, sender: "Sarah Johnson", content: "Perfect, thank you! Should I arrive a few minutes early?", time: "10:22 AM", incoming: true },
  { id: 4, sender: "You", content: "Yes, please arrive 10-15 minutes early to complete any remaining paperwork. See you tomorrow!", time: "10:25 AM", incoming: false },
  { id: 5, sender: "Sarah Johnson", content: "Thanks for the confirmation! I'll be there on time.", time: "10:27 AM", incoming: true },
];

const Inbox = () => {
  const [selectedConvo, setSelectedConvo] = useState(conversations[0]);
  const [searchQuery, setSearchQuery] = useState("");
  const [newMessage, setNewMessage] = useState("");
  const [messages, setMessages] = useState(messagesData);
  const [aiLoading, setAiLoading] = useState(false);
  const { toast } = useToast();

  const handleSend = () => {
    if (!newMessage.trim()) return;
    const msg = {
      id: messages.length + 1,
      sender: "You",
      content: newMessage,
      time: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
      incoming: false,
    };
    setMessages((prev) => [...prev, msg]);
    setNewMessage("");
  };

  const handleAiSuggest = async () => {
    setAiLoading(true);
    try {
      // When FastAPI backend is ready, this will call: POST /api/v1/ai/suggest-reply
      // For now, simulate AI suggestion
      await new Promise((r) => setTimeout(r, 1200));
      const lastIncoming = [...messages].reverse().find((m) => m.incoming);
      const suggestions: Record<string, string> = {
        "Thanks for the confirmation! I'll be there on time.":
          "You're welcome, Sarah! We look forward to seeing you. If anything changes, don't hesitate to reach out. Have a great day! 😊",
        "Can I reschedule to Thursday?":
          "Of course! Let me check our availability for Thursday. Would morning or afternoon work better for you?",
        "I've completed the intake form":
          "Thank you for completing the intake form, Emma! Everything looks good on our end. We'll see you at your scheduled appointment.",
        "What documents do I need to bring?":
          "Great question, David! Please bring a valid photo ID, your insurance card, and any relevant medical records. Let me know if you have other questions!",
        "Thank you so much for your help!":
          "You're very welcome, Lisa! It was a pleasure assisting you. Don't hesitate to reach out if you need anything else.",
        "Is there availability next week?":
          "Hi Tom! Yes, we have several slots available next week. Would you prefer Monday, Wednesday, or Friday? I can share the available times.",
      };
      const suggestion = lastIncoming
        ? suggestions[lastIncoming.content] || "Thank you for your message! I'd be happy to help you with that. Let me look into it and get back to you shortly."
        : "How can I assist you today?";
      setNewMessage(suggestion);
      toast({ title: "AI Suggestion Ready", description: "Review and edit the suggested reply before sending." });
    } catch {
      toast({ title: "AI unavailable", description: "Could not generate suggestion. Please type manually.", variant: "destructive" });
    } finally {
      setAiLoading(false);
    }
  };

  return (
    <div className="page-enter h-screen flex flex-col">
      <PageHeader title="Inbox" subtitle="All customer communication in one place" />

      <div className="flex flex-1 overflow-hidden">
        {/* Conversation List */}
        <div className="w-[360px] border-r border-border flex flex-col bg-card">
          <div className="p-3 border-b border-border">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
              <Input
                placeholder="Search conversations..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="pl-9 bg-muted/50 border-0"
              />
            </div>
          </div>
          <div className="flex-1 overflow-y-auto">
            {conversations.map((convo) => (
              <button
                key={convo.id}
                onClick={() => setSelectedConvo(convo)}
                className={cn(
                  "w-full flex items-start gap-3 px-4 py-3 text-left transition-colors border-b border-border/50",
                  selectedConvo.id === convo.id
                    ? "bg-primary/5 border-l-2 border-l-primary"
                    : "hover:bg-muted/50"
                )}
              >
                <div className="w-10 h-10 rounded-full bg-primary/10 flex items-center justify-center flex-shrink-0 mt-0.5">
                  <span className="text-sm font-semibold text-primary">{convo.name[0]}</span>
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-medium text-foreground">{convo.name}</span>
                    <span className="text-xs text-muted-foreground">{convo.time}</span>
                  </div>
                  <p className="text-xs text-muted-foreground truncate mt-0.5">{convo.lastMessage}</p>
                  <div className="flex items-center gap-2 mt-1">
                    <span className={cn(
                      "text-[10px] font-medium px-1.5 py-0.5 rounded",
                      convo.channel === "email" ? "bg-primary/10 text-primary" : "bg-accent/10 text-accent"
                    )}>
                      {convo.channel.toUpperCase()}
                    </span>
                    {convo.unread && <span className="w-2 h-2 rounded-full bg-primary" />}
                  </div>
                </div>
              </button>
            ))}
          </div>
        </div>

        {/* Message Thread */}
        <div className="flex-1 flex flex-col bg-background">
          {/* Thread Header */}
          <div className="flex items-center justify-between px-6 py-4 border-b border-border bg-card">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-full bg-primary/10 flex items-center justify-center">
                <span className="text-sm font-semibold text-primary">{selectedConvo.name[0]}</span>
              </div>
              <div>
                <p className="text-sm font-semibold text-foreground">{selectedConvo.name}</p>
                <p className="text-xs text-muted-foreground">{selectedConvo.email}</p>
              </div>
            </div>
            <div className="flex items-center gap-1">
              <Button variant="ghost" size="icon"><Phone className="w-4 h-4" /></Button>
              <Button variant="ghost" size="icon"><Mail className="w-4 h-4" /></Button>
              <Button variant="ghost" size="icon"><Star className="w-4 h-4" /></Button>
              <Button variant="ghost" size="icon"><MoreVertical className="w-4 h-4" /></Button>
            </div>
          </div>

          {/* Messages */}
          <div className="flex-1 overflow-y-auto p-6 space-y-4">
            {messages.map((msg) => (
              <div key={msg.id} className={cn("flex", msg.incoming ? "justify-start" : "justify-end")}>
                <div
                  className={cn(
                    "max-w-[70%] rounded-2xl px-4 py-3",
                    msg.incoming
                      ? "bg-card border border-border rounded-bl-md"
                      : "bg-primary text-primary-foreground rounded-br-md"
                  )}
                >
                  <p className="text-sm">{msg.content}</p>
                  <p className={cn(
                    "text-[10px] mt-1",
                    msg.incoming ? "text-muted-foreground" : "text-primary-foreground/70"
                  )}>
                    {msg.time}
                  </p>
                </div>
              </div>
            ))}
          </div>

          {/* Compose */}
          <div className="p-4 border-t border-border bg-card">
            <div className="flex items-center gap-2">
              <Button variant="ghost" size="icon"><Paperclip className="w-4 h-4" /></Button>
              <Button
                variant="outline"
                size="icon"
                onClick={handleAiSuggest}
                disabled={aiLoading}
                title="AI Suggest Reply"
                className="text-primary border-primary/30 hover:bg-primary/10"
              >
                {aiLoading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Sparkles className="w-4 h-4" />}
              </Button>
              <Input
                placeholder="Type a message..."
                value={newMessage}
                onChange={(e) => setNewMessage(e.target.value)}
                className="flex-1"
                onKeyDown={(e) => e.key === "Enter" && handleSend()}
              />
              <Button size="icon" onClick={handleSend}><Send className="w-4 h-4" /></Button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Inbox;
