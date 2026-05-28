import React from "react";
import GlassCard from "./GlassCard.jsx";

function formatItem(i) {
  const field = i.field ? ` · ${i.field}` : "";
  const who = i.changed_by || "system";
  return `${i.action}${field} · by ${who}`;
}

export default function AuditTimeline({ logs, loading }) {
  return (
    <GlassCard title="Audit Timeline">
      <div className="space-y-3">
        {loading ? (
          <div className="text-sm text-slate-400">Loading…</div>
        ) : logs?.length ? (
          logs.slice(0, 20).map((l) => (
            <div key={l.id} className="flex gap-3">
              <div className="mt-1 h-2 w-2 rounded-full bg-esg-400" />
              <div className="flex-1">
                <div className="text-sm">{formatItem(l)}</div>
                <div className="text-xs text-slate-400">{new Date(l.changed_at).toLocaleString()}</div>
              </div>
            </div>
          ))
        ) : (
          <div className="text-sm text-slate-400">No audit events yet.</div>
        )}
      </div>
    </GlassCard>
  );
}

