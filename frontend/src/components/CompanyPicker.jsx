import React, { useEffect, useMemo, useState } from "react";
import GlassCard from "./GlassCard.jsx";
import { createCompany, listCompanies } from "../api/endpoints.js";

export default function CompanyPicker({ value, onChange }) {
  const [companies, setCompanies] = useState([]);
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState(null);
  const [creating, setCreating] = useState(false);
  const [name, setName] = useState("");
  const [slug, setSlug] = useState("");

  const refresh = async () => {
    setLoading(true);
    setErr(null);
    try {
      const data = await listCompanies();
      setCompanies(data);
      if (!value && data?.[0]) onChange?.(data[0].id);
    } catch (e) {
      setErr(e?.response?.data?.detail || e.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    refresh();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const selected = useMemo(() => companies.find((c) => c.id === value) || null, [companies, value]);

  const onCreate = async () => {
    setCreating(true);
    setErr(null);
    try {
      const c = await createCompany({ name, slug });
      await refresh();
      onChange?.(c.id);
      setName("");
      setSlug("");
    } catch (e) {
      setErr(e?.response?.data?.detail || e.message);
    } finally {
      setCreating(false);
    }
  };

  return (
    <GlassCard
      title="Tenant"
      right={
        loading ? (
          <div className="text-xs text-slate-400">Loading…</div>
        ) : (
          <div className="text-xs text-slate-400">{companies.length} companies</div>
        )
      }
    >
      {err && <div className="mb-3 rounded-xl border border-rose-500/30 bg-rose-500/10 px-4 py-3 text-sm">{err}</div>}
      <div className="flex flex-col gap-3 md:flex-row md:items-end">
        <div className="flex-1">
          <label className="text-xs text-slate-300">Select company</label>
          <select
            value={value || ""}
            onChange={(e) => onChange?.(e.target.value)}
            className="mt-1 w-full rounded-xl border border-white/10 bg-slate-950/40 px-3 py-2 text-sm outline-none"
          >
            <option value="" disabled>
              {companies.length ? "Choose…" : "No companies yet"}
            </option>
            {companies.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name} ({c.slug})
              </option>
            ))}
          </select>
        </div>
        <div className="flex-1">
          <label className="text-xs text-slate-300">Create company</label>
          <div className="mt-1 grid grid-cols-2 gap-2">
            <input
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="Name"
              className="rounded-xl border border-white/10 bg-slate-950/40 px-3 py-2 text-sm outline-none"
            />
            <input
              value={slug}
              onChange={(e) => setSlug(e.target.value)}
              placeholder="slug"
              className="rounded-xl border border-white/10 bg-slate-950/40 px-3 py-2 text-sm outline-none"
            />
          </div>
        </div>
        <button
          disabled={!name || !slug || creating}
          onClick={onCreate}
          className="rounded-xl bg-esg-500 px-4 py-2 text-sm font-semibold text-slate-950 hover:bg-esg-400 disabled:opacity-50"
        >
          Create
        </button>
      </div>
      {selected && <div className="mt-3 text-xs text-slate-400">Current tenant ID: {selected.id}</div>}
    </GlassCard>
  );
}

