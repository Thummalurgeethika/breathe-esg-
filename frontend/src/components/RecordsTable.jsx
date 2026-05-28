import React, { useMemo, useState } from "react";
import GlassCard from "./GlassCard.jsx";
import { approveRecord, editRecord, rejectRecord } from "../api/endpoints.js";

function Badge({ children, tone = "slate" }) {
  const map = {
    slate: "border-white/10 bg-white/5 text-slate-200",
    green: "border-esg-400/30 bg-esg-500/10 text-esg-100",
    red: "border-rose-500/30 bg-rose-500/10 text-rose-100",
    amber: "border-amber-400/30 bg-amber-500/10 text-amber-100"
  };
  return <span className={`rounded-full border px-2 py-1 text-xs ${map[tone]}`}>{children}</span>;
}

function EditModal({ record, onClose, onSave }) {
  const [form, setForm] = useState({
    scope: record.scope,
    activity_type: record.activity_type,
    activity_date: record.activity_date || "",
    quantity: record.quantity ?? "",
    unit: record.unit ?? "",
    facility_code: record.facility_code ?? "",
    vendor: record.vendor ?? ""
  });
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState(null);

  const submit = async () => {
    setBusy(true);
    setErr(null);
    try {
      await onSave(form);
      onClose();
    } catch (e) {
      setErr(e?.response?.data?.detail || "Failed to save changes.");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 grid place-items-center bg-black/60 p-4">
      <div className="w-full max-w-2xl rounded-2xl border border-white/10 bg-slate-950/90 shadow-soft backdrop-blur">
        <div className="flex items-center justify-between border-b border-white/10 px-5 py-4">
          <div className="text-sm font-semibold">Edit record</div>
          <button onClick={onClose} className="text-sm text-slate-300 hover:text-white">
            Close
          </button>
        </div>
        <div className="p-5">
          {err && <div className="mb-3 rounded-xl border border-rose-500/30 bg-rose-500/10 px-4 py-3 text-sm">{err}</div>}
          <div className="grid gap-3 md:grid-cols-2">
            <div>
              <label className="text-xs text-slate-300">Scope</label>
              <select
                value={form.scope}
                onChange={(e) => setForm((p) => ({ ...p, scope: e.target.value }))}
                className="mt-1 w-full rounded-xl border border-white/10 bg-slate-950/40 px-3 py-2 text-sm outline-none"
              >
                <option value="SCOPE_1">Scope 1</option>
                <option value="SCOPE_2">Scope 2</option>
                <option value="SCOPE_3">Scope 3</option>
              </select>
            </div>
            <div>
              <label className="text-xs text-slate-300">Activity date</label>
              <input
                value={form.activity_date}
                onChange={(e) => setForm((p) => ({ ...p, activity_date: e.target.value }))}
                placeholder="YYYY-MM-DD"
                className="mt-1 w-full rounded-xl border border-white/10 bg-slate-950/40 px-3 py-2 text-sm outline-none"
              />
            </div>
            <div className="md:col-span-2">
              <label className="text-xs text-slate-300">Activity type</label>
              <input
                value={form.activity_type}
                onChange={(e) => setForm((p) => ({ ...p, activity_type: e.target.value }))}
                className="mt-1 w-full rounded-xl border border-white/10 bg-slate-950/40 px-3 py-2 text-sm outline-none"
              />
            </div>
            <div>
              <label className="text-xs text-slate-300">Quantity</label>
              <input
                value={form.quantity}
                onChange={(e) => setForm((p) => ({ ...p, quantity: e.target.value }))}
                className="mt-1 w-full rounded-xl border border-white/10 bg-slate-950/40 px-3 py-2 text-sm outline-none"
              />
            </div>
            <div>
              <label className="text-xs text-slate-300">Unit</label>
              <input
                value={form.unit}
                onChange={(e) => setForm((p) => ({ ...p, unit: e.target.value }))}
                className="mt-1 w-full rounded-xl border border-white/10 bg-slate-950/40 px-3 py-2 text-sm outline-none"
              />
            </div>
            <div>
              <label className="text-xs text-slate-300">Facility / meter</label>
              <input
                value={form.facility_code}
                onChange={(e) => setForm((p) => ({ ...p, facility_code: e.target.value }))}
                className="mt-1 w-full rounded-xl border border-white/10 bg-slate-950/40 px-3 py-2 text-sm outline-none"
              />
            </div>
            <div>
              <label className="text-xs text-slate-300">Vendor / employee</label>
              <input
                value={form.vendor}
                onChange={(e) => setForm((p) => ({ ...p, vendor: e.target.value }))}
                className="mt-1 w-full rounded-xl border border-white/10 bg-slate-950/40 px-3 py-2 text-sm outline-none"
              />
            </div>
          </div>
          <div className="mt-4 flex justify-end gap-2">
            <button onClick={onClose} className="rounded-xl border border-white/10 bg-white/5 px-4 py-2 text-sm hover:bg-white/10">
              Cancel
            </button>
            <button disabled={busy} onClick={submit} className="rounded-xl bg-esg-500 px-4 py-2 text-sm font-semibold text-slate-950 hover:bg-esg-400 disabled:opacity-50">
              Save
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

export default function RecordsTable({ companyId, records, loading, onChanged }) {
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("");
  const [scope, setScope] = useState("");
  const [selected, setSelected] = useState(null);
  const [busyId, setBusyId] = useState(null);
  const [err, setErr] = useState(null);

  const filtered = useMemo(() => {
    const s = search.trim().toLowerCase();
    return (records || [])
      .filter((r) => (status ? r.status === status : true))
      .filter((r) => (scope ? r.scope === scope : true))
      .filter((r) => (s ? `${r.activity_type} ${r.scope} ${r.source_type}`.toLowerCase().includes(s) : true));
  }, [records, search, status, scope]);

  const act = async (record, fn) => {
    setErr(null);
    setBusyId(record.id);
    try {
      await fn();
      onChanged?.();
    } catch (e) {
      setErr(e?.response?.data?.detail || e.message);
    } finally {
      setBusyId(null);
    }
  };

  return (
    <GlassCard
      title="Analyst Review Queue"
      right={
        <div className="flex items-center gap-2">
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search…"
            className="w-40 rounded-xl border border-white/10 bg-slate-950/40 px-3 py-2 text-sm outline-none"
          />
          <select value={status} onChange={(e) => setStatus(e.target.value)} className="rounded-xl border border-white/10 bg-slate-950/40 px-3 py-2 text-sm outline-none">
            <option value="">All status</option>
            <option value="PENDING">Pending</option>
            <option value="APPROVED">Approved</option>
            <option value="REJECTED">Rejected</option>
            <option value="FAILED_VALIDATION">Failed validation</option>
          </select>
          <select value={scope} onChange={(e) => setScope(e.target.value)} className="rounded-xl border border-white/10 bg-slate-950/40 px-3 py-2 text-sm outline-none">
            <option value="">All scopes</option>
            <option value="SCOPE_1">Scope 1</option>
            <option value="SCOPE_2">Scope 2</option>
            <option value="SCOPE_3">Scope 3</option>
          </select>
        </div>
      }
    >
      {err && <div className="mb-3 rounded-xl border border-rose-500/30 bg-rose-500/10 px-4 py-3 text-sm">{err}</div>}
      <div className="overflow-auto">
        <table className="min-w-full text-sm">
          <thead className="text-left text-xs text-slate-300">
            <tr className="border-b border-white/10">
              <th className="py-3 pr-3">Type</th>
              <th className="py-3 pr-3">Scope</th>
              <th className="py-3 pr-3">Activity</th>
              <th className="py-3 pr-3">Date</th>
              <th className="py-3 pr-3">Total</th>
              <th className="py-3 pr-3">Status</th>
              <th className="py-3 pr-3">Flags</th>
              <th className="py-3 pr-3"></th>
            </tr>
          </thead>
          <tbody className="text-slate-100">
            {loading ? (
              <tr>
                <td className="py-6 text-slate-400" colSpan={8}>
                  Loading…
                </td>
              </tr>
            ) : filtered.length ? (
              filtered.map((r) => (
                <tr key={r.id} className="border-b border-white/5 hover:bg-white/5">
                  <td className="py-3 pr-3">{r.source_type}</td>
                  <td className="py-3 pr-3">{r.scope}</td>
                  <td className="py-3 pr-3">{r.activity_type}</td>
                  <td className="py-3 pr-3">{r.activity_date || "—"}</td>
                  <td className="py-3 pr-3">{r.total_emission ?? "—"}</td>
                  <td className="py-3 pr-3">
                    {r.status === "APPROVED" ? <Badge tone="green">APPROVED</Badge> : null}
                    {r.status === "PENDING" ? <Badge tone="amber">PENDING</Badge> : null}
                    {r.status === "REJECTED" ? <Badge tone="red">REJECTED</Badge> : null}
                    {r.status === "FAILED_VALIDATION" ? <Badge tone="red">FAILED</Badge> : null}
                  </td>
                  <td className="py-3 pr-3">
                    {r.is_suspicious ? <Badge tone="amber">SUSPICIOUS</Badge> : <span className="text-xs text-slate-500">—</span>}
                  </td>
                  <td className="py-3 pr-3 text-right">
                    <div className="flex justify-end gap-2">
                      <button
                        onClick={() => setSelected(r)}
                        className="rounded-xl border border-white/10 bg-white/5 px-3 py-2 text-xs hover:bg-white/10"
                      >
                        Edit
                      </button>
                      <button
                        disabled={busyId === r.id || r.locked || r.status !== "PENDING"}
                        onClick={() => act(r, () => approveRecord(companyId, r.id))}
                        className="rounded-xl bg-esg-500 px-3 py-2 text-xs font-semibold text-slate-950 hover:bg-esg-400 disabled:opacity-50"
                      >
                        Approve
                      </button>
                      <button
                        disabled={busyId === r.id || r.locked || r.status !== "PENDING"}
                        onClick={() => act(r, () => rejectRecord(companyId, r.id))}
                        className="rounded-xl border border-rose-500/30 bg-rose-500/10 px-3 py-2 text-xs font-semibold text-rose-100 hover:bg-rose-500/15 disabled:opacity-50"
                      >
                        Reject
                      </button>
                    </div>
                  </td>
                </tr>
              ))
            ) : (
              <tr>
                <td className="py-6 text-slate-400" colSpan={8}>
                  No records.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      {selected && (
        <EditModal
          record={selected}
          onClose={() => setSelected(null)}
          onSave={(patch) => editRecord(companyId, selected.id, patch).then(() => onChanged?.())}
        />
      )}
    </GlassCard>
  );
}

