import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { authService } from "../services/authService";
import { tokens } from "../services/api";

const AuthContext = createContext(null);
export const useAuth = () => useContext(AuthContext);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(!!tokens.access); // restoring a session?

  useEffect(() => {
    if (!tokens.access) return;
    authService.me().then(setUser).catch(() => tokens.clear()).finally(() => setLoading(false));
  }, []);

  // The axios interceptor fires this when the refresh token is no longer valid.
  useEffect(() => {
    const onLogout = () => setUser(null);
    window.addEventListener("mk:logout", onLogout);
    return () => window.removeEventListener("mk:logout", onLogout);
  }, []);

  const login = useCallback(async (email, password) => {
    const u = await authService.login(email, password);
    setUser(u);
    return u;
  }, []);
  const logout = useCallback(async () => { await authService.logout(); setUser(null); }, []);

  const value = useMemo(() => ({ user, loading, login, logout, isAuthenticated: !!user }), [user, loading, login, logout]);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
