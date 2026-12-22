import { useState, useEffect, type ReactNode } from "react";
import { Shield, LockKeyhole, Radar, LogOut } from "lucide-react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import axios from "axios";
import { demo } from "./api";
import { http, setToken, setExpiredHandler } from "./http";
import "./auth.css";

export type Identity = { username: string; role: "analyst" | "viewer" };

export function AuthGate({
  children,
}: {
  children: (user: Identity, logout: () => void) => ReactNode;
}) {
  const [user, setUser] = useState<Identity | null>(null);
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const [client, setClient] = useState(() => new QueryClient());
  const [expiry, setExpiry] = useState(0);

  function clear(message = "") {
    setToken(null);
    setUser(null);
    setExpiry(0);
    setMessage(message);
  }
  useEffect(() => {
    setExpiredHandler(() => clear("Sessione terminata. Accedi nuovamente."));
    return () => setExpiredHandler(null);
  }, []);
  useEffect(() => {
    if (!expiry) return;
    const timer = window.setTimeout(
      () => clear("Sessione scaduta. Accedi nuovamente."),
      Math.max(0, expiry - Date.now()),
    );
    return () => window.clearTimeout(timer);
  }, [expiry]);

  async function login() {
    setBusy(true);
    setMessage("");
    try {
      if (demo) {
        setClient(new QueryClient());
        setUser({ username: "analista-demo", role: "analyst" });
        return;
      }
      const { data } = await http.post("/auth/login", { username, password });
      setToken(data.access_token);
      const identity = (await http.get<Identity>("/auth/me")).data;
      setClient(new QueryClient()); // Never reuse another user's cache.
      setUser(identity);
      setExpiry(Date.now() + data.expires_in * 1000);
    } catch (error) {
      setToken(null);
      setMessage(
        axios.isAxiosError(error) && error.response?.status === 429
          ? "Troppi tentativi. Attendi prima di riprovare."
          : "Accesso non riuscito. Controlla credenziali e backend.",
      );
    } finally {
      setBusy(false);
      setPassword("");
    }
  }

  async function logout() {
    setBusy(true);
    try {
      if (!demo) await http.post("/auth/logout");
      clear("Sessione terminata.");
    } catch {
      clear(
        "Logout locale effettuato. Revoca sul server non confermata: il token ha durata limitata.",
      );
    } finally {
      setBusy(false);
    }
  }

  if (user)
    return (
      <QueryClientProvider client={client}>
        {children(user, () => {
          if (!busy) void logout();
        })}
      </QueryClientProvider>
    );

  return (
    <div className="auth-page">
      <div className="auth-visual">
        <div className="auth-brand">
          <Shield /> SENTINEL <small>OSINT / LAB 09</small>
        </div>
        <div className="auth-radar">
          <Radar size={128} strokeWidth={0.9} />
        </div>
        <div>
          <h1>Intelligence operations</h1>
          <p>Accesso controllato al laboratorio</p>
        </div>
      </div>
      <div className="auth-card">
        <LockKeyhole className="auth-lock" />
        <small>{demo ? "MODALITÀ DEMO OFFLINE" : "ACCESSO LOCALE · JWT"}</small>
        <h2>{demo ? "Accedi al laboratorio" : "Identificazione operatore"}</h2>
        {demo ? (
          <>
            <p>La demo non autentica utenti e non comunica con il backend.</p>
            <button className="primary" onClick={login} disabled={busy}>
              Entra nella demo
            </button>
          </>
        ) : (
          <form
            onSubmit={(e) => {
              e.preventDefault();
              void login();
            }}
          >
            <label htmlFor="username">Nome operatore</label>
            <input
              id="username"
              value={username}
              required
              maxLength={80}
              autoComplete="username"
              onChange={(e) => setUsername(e.target.value)}
            />
            <label htmlFor="password">Password</label>
            <input
              id="password"
              value={password}
              required
              maxLength={128}
              type="password"
              autoComplete="current-password"
              onChange={(e) => setPassword(e.target.value)}
            />
            <button type="submit" className="primary" disabled={busy}>
              {busy ? "Verifica…" : "Accedi"}
            </button>
          </form>
        )}
        {message && <p role="status">{message}</p>}
        <div className="auth-note">
          <span>●</span> {demo ? "Dati sintetici" : "Sessione di 15 minuti"}
        </div>
      </div>
    </div>
  );
}

export function Operator({
  user,
  logout,
}: {
  user: Identity;
  logout: () => void;
}) {
  return (
    <div className="operator">
      <small>{user.role.toUpperCase()}</small>
      <div>{user.username}</div>
      <button onClick={logout}>
        <LogOut /> Esci
      </button>
    </div>
  );
}