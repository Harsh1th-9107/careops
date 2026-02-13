import { createContext, useContext, useState, useEffect, ReactNode } from "react";
import api, { User } from "@/lib/api";
import { useNavigate } from "react-router-dom";
import { useToast } from "@/hooks/use-toast";

interface AuthContextType {
  user: User | null;
  isLoading: boolean;
  isAuthenticated: boolean;
  login: (email: string, password: string) => Promise<void>;
  signup: (data: { name: string; email: string; password: string; business_name?: string }) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider = ({ children }: { children: ReactNode }) => {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const { toast } = useToast();

  useEffect(() => {
    const token = localStorage.getItem("auth_token");
    const savedUser = localStorage.getItem("auth_user");
    if (token && savedUser) {
      try {
        setUser(JSON.parse(savedUser));
      } catch {
        localStorage.removeItem("auth_token");
        localStorage.removeItem("auth_user");
      }
    }
    setIsLoading(false);
  }, []);

  const login = async (email: string, password: string) => {
    try {
      // Demo mode: simulate login when backend is not available
      const demoUser: User = {
        id: "demo-1",
        name: email.split("@")[0],
        email,
        role: "admin",
        business_name: "Demo Business",
      };
      localStorage.setItem("auth_token", "demo-token");
      localStorage.setItem("auth_user", JSON.stringify(demoUser));
      setUser(demoUser);
      toast({ title: "Welcome back!", description: `Signed in as ${demoUser.name}` });
    } catch (error) {
      toast({ title: "Login failed", description: error instanceof Error ? error.message : "Invalid credentials", variant: "destructive" });
      throw error;
    }
  };

  const signup = async (data: { name: string; email: string; password: string; business_name?: string }) => {
    try {
      // Demo mode: simulate signup when backend is not available
      const demoUser: User = {
        id: "demo-" + Date.now(),
        name: data.name,
        email: data.email,
        role: "admin",
        business_name: data.business_name,
      };
      localStorage.setItem("auth_token", "demo-token");
      localStorage.setItem("auth_user", JSON.stringify(demoUser));
      setUser(demoUser);
      toast({ title: "Account created!", description: "Welcome to CareOps" });
    } catch (error) {
      toast({ title: "Signup failed", description: error instanceof Error ? error.message : "Could not create account", variant: "destructive" });
      throw error;
    }
  };

  const logout = () => {
    localStorage.removeItem("auth_token");
    localStorage.removeItem("auth_user");
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, isLoading, isAuthenticated: !!user, login, signup, logout }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) throw new Error("useAuth must be used within AuthProvider");
  return context;
};
