import React from "react";
import GlassCard from "./GlassCard.jsx";

function Kpi({ label, value, hint }) {
  return (
    <div className="rounded-2xl border border-white/10 bg-white/5 p-4 shadow-soft">
      <div className="text-xs text-slate-300">{label}</div>
      <div className="mt-1 text-2xl font-semibold">{value}</div>
      {hint && <div className="mt-1 text-xs text-slate-400">{hint}</div>}
    </div>
  );
}

export default function KpiCards({ kpis }) {
  return (
    <div className="grid gap-4 md:grid-cols-4">
      <Kpi label="Total emissions (approved)" value={(kpis?.total_emissions_kgco2e || 0).toFixed(2)} hint="kgCO2e" />
      <Kpi label="Pending reviews" value={kpis?.pending_reviews || 0} />
      <Kpi label="Failed validations" value={kpis?.failed_validations || 0} />
      <Kpi label="Suspicious rows" value={kpis?.suspicious_records || 0} />
    </div>
  );
}

