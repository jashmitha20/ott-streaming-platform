import { createContext, useContext, useMemo, useState } from "react";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    const value = localStorage.getItem("ott_user");
    if (!value) return null;
    try {
      return JSON.parse(value);
    } catch {
      localStorage.removeItem("ott_user");
      localStorage.removeItem("ott_token");
      return null;
    }
  });

  const login = (nextUser, token) => {
    localStorage.setItem("ott_user", JSON.stringify(nextUser));
    localStorage.setItem("ott_token", token);
    setUser(nextUser);
  };

  const logout = () => {
    localStorage.removeItem("ott_user");
    localStorage.removeItem("ott_token");
    setUser(null);
  };

  const value = useMemo(() => ({ user, login, logout, isAuthenticated: Boolean(user) }), [user]);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within AuthProvider");
  }
  return context;
}
