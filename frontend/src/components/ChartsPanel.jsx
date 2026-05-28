import React from "react";
import GlassCard from "./GlassCard.jsx";
import { Bar, BarChart, CartesianGrid, Line, LineChart, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

export default function ChartsPanel({ analytics }) {
  const byScope = (analytics?.by_scope || []).map((r) => ({ name: r.scope, total: Number(r.total || 0) }));
  const bySource = (analytics?.by_source || []).map((r) => ({ name: r.source_type, total: Number(r.total || 0) }));
  const trend = (analytics?.trend || []).map((r) => ({ date: r.date, total: Number(r.total || 0) }));

  return (
    <div className="grid gap-4 lg:grid-cols-3">
      <GlassCard title="Emissions by Scope">
        <div className="h-56">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={byScope}>
              <CartesianGrid stroke="rgba(255,255,255,0.08)" />
              <XAxis dataKey="name" stroke="rgba(255,255,255,0.55)" tick={{ fontSize: 12 }} />
              <YAxis stroke="rgba(255,255,255,0.55)" tick={{ fontSize: 12 }} />
              <Tooltip contentStyle={{ background: "rgba(15,23,42,0.95)", border: "1px solid rgba(255,255,255,0.1)" }} />
              <Bar dataKey="total" fill="rgba(8, 193, 154, 0.85)" radius={[8, 8, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </GlassCard>
      <GlassCard title="Source Contribution">
        <div className="h-56">
          <ResponsiveContainer width="100%" height="100%">
            <PieChart>
              <Tooltip contentStyle={{ background: "rgba(15,23,42,0.95)", border: "1px solid rgba(255,255,255,0.1)" }} />
              <Pie data={bySource} dataKey="total" nameKey="name" outerRadius={80} fill="rgba(148,163,184,0.7)" />
            </PieChart>
          </ResponsiveContainer>
        </div>
        <div className="mt-2 text-xs text-slate-400">Totals include approved records only.</div>
      </GlassCard>
      <GlassCard title="Emissions Trend">
        <div className="h-56">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={trend}>
              <CartesianGrid stroke="rgba(255,255,255,0.08)" />
              <XAxis dataKey="date" stroke="rgba(255,255,255,0.55)" tick={{ fontSize: 12 }} />
              <YAxis stroke="rgba(255,255,255,0.55)" tick={{ fontSize: 12 }} />
              <Tooltip contentStyle={{ background: "rgba(15,23,42,0.95)", border: "1px solid rgba(255,255,255,0.1)" }} />
              <Line type="monotone" dataKey="total" stroke="rgba(34,211,238,0.9)" strokeWidth={2} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </GlassCard>
    </div>
  );
}

