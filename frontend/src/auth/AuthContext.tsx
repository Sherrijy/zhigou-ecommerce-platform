import { createContext, ReactNode, useContext, useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { login as loginApi, logout as logoutApi, me as meApi, register as registerApi } from "../api/shop";
import { User } from "../types";

interface AuthContextValue {
  user: User | null;
  token: string | null;
  ready: boolean;
  isAdmin: boolean;
  login: (email: string, password: string) => Promise<User>;
  register: (email: string, password: string, nickname: string) => Promise<User>;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

function loadUser() {
  const raw = localStorage.getItem("user");
  if (!raw) return null;
  try {
    return JSON.parse(raw) as User;
  } catch {
    return null;
  }
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const navigate = useNavigate();
  const [user, setUser] = useState<User | null>(() => loadUser());
  const [savedToken, setSavedToken] = useState<string | null>(() => localStorage.getItem("token"));
  const [ready, setReady] = useState(false);

  function persist(nextUser: User, nextToken: string) {
    localStorage.setItem("token", nextToken);
    localStorage.setItem("user", JSON.stringify(nextUser));
    setSavedToken(nextToken);
    setUser(nextUser);
  }

  useEffect(() => {
    let mounted = true;

    async function hydrate() {
      if (!savedToken) {
        setReady(true);
        return;
      }
      try {
        const data = await meApi();
        if (mounted) {
          const current = data.user;
          localStorage.setItem("user", JSON.stringify(current));
          setUser(current);
        }
      } catch {
        localStorage.removeItem("token");
        localStorage.removeItem("user");
        if (mounted) {
          setSavedToken(null);
          setUser(null);
        }
      } finally {
        if (mounted) setReady(true);
      }
    }

    hydrate();
    return () => {
      mounted = false;
    };
  }, []);

  const value = useMemo<AuthContextValue>(
    () => ({
      user,
      token: savedToken,
      ready,
      isAdmin: user?.role === "admin",
      async login(email, password) {
        const data = await loginApi(email, password);
        persist(data.user, data.token);
        return data.user;
      },
      async register(email, password, nickname) {
        const data = await registerApi(email, password, nickname);
        persist(data.user, data.token);
        return data.user;
      },
      async logout() {
        try {
          if (savedToken) await logoutApi();
        } catch {
          // Local logout is still the source of truth for the browser.
        } finally {
          localStorage.removeItem("token");
          localStorage.removeItem("user");
          setSavedToken(null);
          setUser(null);
          navigate("/login");
        }
      },
    }),
    [navigate, ready, savedToken, user],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error("useAuth must be used within AuthProvider");
  return context;
}
