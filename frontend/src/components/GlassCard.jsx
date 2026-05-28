import React from "react";

export default function GlassCard({ title, right, children, className = "" }) {
  return (
    <div className={`rounded-2xl border border-white/10 bg-white/5 shadow-soft backdrop-blur-xs ${className}`}>
      {(title || right) && (
        <div className="flex items-center justify-between border-b border-white/10 px-5 py-4">
          <div className="text-sm font-semibold tracking-wide text-slate-100">{title}</div>
          {right}
        </div>
      )}
      <div className="p-5">{children}</div>
    </div>
  );
}

