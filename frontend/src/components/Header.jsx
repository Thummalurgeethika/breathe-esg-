import React from "react";
import { clearToken } from "../lib/auth.js";

export default function Header({ company, user }) {
  return (
    <div className="flex items-center justify-between py-6">
      <div className="flex items-center gap-3">
        <div className="h-10 w-10 rounded-xl bg-esg-500/20 ring-1 ring-esg-500/30 grid place-items-center">
          <div className="h-5 w-5 rounded bg-esg-400 shadow" />
        </div>
        <div>
          <div className="text-lg font-semibold leading-tight">Enterprise ESG Emissions Platform</div>
          <div className="text-xs text-slate-300">
            {company ? `Tenant: ${company.name}` : "Select a tenant to begin"} · Analyst: {user?.username || "—"}
          </div>
        </div>
      </div>
      <button
        onClick={() => {
          clearToken();
          window.location.href = "/login";
        }}
        className="rounded-xl border border-white/10 bg-white/5 px-4 py-2 text-sm text-slate-100 hover:bg-white/10"
      >
        Sign out
      </button>
    </div>
  );
}

