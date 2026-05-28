import React, { useState } from "react";
import { login } from "../api/endpoints.js";
import { setToken } from "../lib/auth.js";

export default function Login() {
  const [username, setUsername] = useState("admin");
  const [password, setPassword] = useState("admin");
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState(null);

  const onSubmit = async (e) => {
    e.preventDefault();
    setBusy(true);
    setErr(null);
    try {
      const { token } = await login(username, password);
      setToken(token);
      window.location.href = "/";
    } catch (error) {
      setErr(error?.response?.data?.detail || "Login failed.");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="min-h-screen grid place-items-center p-4">
      <div className="w-full max-w-md rounded-3xl border border-white/10 bg-white/5 p-8 shadow-soft backdrop-blur">
        <div className="text-lg font-semibold">Sign in</div>
        <div className="mt-1 text-sm text-slate-300">ESG analyst access for ingestion + audit review.</div>
        {err && <div className="mt-4 rounded-xl border border-rose-500/30 bg-rose-500/10 px-4 py-3 text-sm">{err}</div>}
        <form onSubmit={onSubmit} className="mt-6 space-y-4">
          <div>
            <label className="text-xs text-slate-300">Username</label>
            <input
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              className="mt-1 w-full rounded-xl border border-white/10 bg-slate-950/40 px-3 py-2 text-sm outline-none"
            />
          </div>
          <div>
            <label className="text-xs text-slate-300">Password</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="mt-1 w-full rounded-xl border border-white/10 bg-slate-950/40 px-3 py-2 text-sm outline-none"
            />
          </div>
          <button
            disabled={busy}
            className="w-full rounded-xl bg-esg-500 px-4 py-2 text-sm font-semibold text-slate-950 hover:bg-esg-400 disabled:opacity-50"
          >
            {busy ? "Signing in…" : "Sign in"}
          </button>
          <div className="text-xs text-slate-400">
            Demo default (after seeding): <span className="text-slate-200">admin / admin</span>
          </div>
        </form>
      </div>
    </div>
  );
}

