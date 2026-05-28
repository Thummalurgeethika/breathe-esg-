import React, { useMemo, useState } from "react";
import GlassCard from "./GlassCard.jsx";
import { upload } from "../api/endpoints.js";

function UploadCard({ title, subtitle, onPick, disabled }) {
  return (
    <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
      <div className="text-sm font-semibold">{title}</div>
      <div className="mt-1 text-xs text-slate-300">{subtitle}</div>
      <button
        disabled={disabled}
        onClick={onPick}
        className="mt-4 w-full rounded-xl bg-esg-500 px-4 py-2 text-sm font-semibold text-slate-950 hover:bg-esg-400 disabled:opacity-50"
      >
        Upload CSV
      </button>
    </div>
  );
}

export default function UploadCenter({ companyId, onUploaded }) {
  const [busy, setBusy] = useState(false);
  const [lastResult, setLastResult] = useState(null);
  const [error, setError] = useState(null);

  const pickAndUpload = async (sourceType) => {
    setError(null);
    const input = document.createElement("input");
    input.type = "file";
    input.accept = ".csv";
    input.onchange = async (e) => {
      const file = e.target.files?.[0];
      if (!file) return;
      setBusy(true);
      try {
        const result = await upload(sourceType, companyId, file);
        setLastResult({ sourceType, ...result });
        onUploaded?.();
      } catch (err) {
        setError(err?.response?.data?.detail || err.message);
      } finally {
        setBusy(false);
      }
    };
    input.click();
  };

  const right = useMemo(() => {
    if (!lastResult) return null;
    return (
      <div className="text-xs text-slate-300">
        Last upload: <span className="text-slate-100">{lastResult.sourceType}</span> · rows {lastResult.row_count} ·
        invalid {lastResult.invalid_count} · suspicious {lastResult.suspicious_count}
      </div>
    );
  }, [lastResult]);

  return (
    <GlassCard
      title="Upload Center"
      right={right}
      className="bg-gradient-to-br from-white/5 to-esg-500/5"
    >
      <div className="grid gap-4 md:grid-cols-3">
        <UploadCard
          title="SAP Fuel/Procurement"
          subtitle="Messy exports with inconsistent units and mappings."
          disabled={!companyId || busy}
          onPick={() => pickAndUpload("sap")}
        />
        <UploadCard
          title="Utility Electricity"
          subtitle="Portal billing periods, duplicates, overlaps."
          disabled={!companyId || busy}
          onPick={() => pickAndUpload("utility")}
        />
        <UploadCard
          title="Corporate Travel"
          subtitle="Flight/hotel with missing distances and mixed modes."
          disabled={!companyId || busy}
          onPick={() => pickAndUpload("travel")}
        />
      </div>
      {error && <div className="mt-4 rounded-xl border border-rose-500/30 bg-rose-500/10 px-4 py-3 text-sm">{error}</div>}
      {!companyId && <div className="mt-4 text-xs text-slate-400">Select or create a tenant to enable uploads.</div>}
    </GlassCard>
  );
}

