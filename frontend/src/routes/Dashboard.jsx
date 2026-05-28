import React, { useEffect, useMemo, useState } from "react";
import { getAnalytics, listAuditLogs, listRecords, me } from "../api/endpoints.js";
import Header from "../components/Header.jsx";
import KpiCards from "../components/KpiCards.jsx";
import UploadCenter from "../components/UploadCenter.jsx";
import ChartsPanel from "../components/ChartsPanel.jsx";
import RecordsTable from "../components/RecordsTable.jsx";
import AuditTimeline from "../components/AuditTimeline.jsx";
import CompanyPicker from "../components/CompanyPicker.jsx";

export default function Dashboard() {
  const [user, setUser] = useState(null);
  const [companyId, setCompanyId] = useState("");
  const [analytics, setAnalytics] = useState(null);
  const [records, setRecords] = useState([]);
  const [auditLogs, setAuditLogs] = useState([]);
  const [loading, setLoading] = useState(false);
  const [auditLoading, setAuditLoading] = useState(false);

  const refresh = async () => {
    if (!companyId) return;
    setLoading(true);
    try {
      const [a, r] = await Promise.all([getAnalytics(companyId), listRecords(companyId, { page_size: 50 })]);
      setAnalytics(a);
      setRecords(r.results || []);
    } finally {
      setLoading(false);
    }
  };

  const refreshAudit = async () => {
    if (!companyId) return;
    setAuditLoading(true);
    try {
      const l = await listAuditLogs(companyId, { page_size: 50 });
      setAuditLogs(l.results || []);
    } finally {
      setAuditLoading(false);
    }
  };

  useEffect(() => {
    me().then(setUser).catch(() => setUser(null));
  }, []);

  useEffect(() => {
    refresh();
    refreshAudit();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [companyId]);

  const company = useMemo(() => null, []);

  return (
    <div className="mx-auto max-w-7xl px-4 pb-10">
      <Header company={companyId ? { id: companyId, name: "Selected company" } : null} user={user} />
      <div className="space-y-4">
        <CompanyPicker value={companyId} onChange={setCompanyId} />
        <KpiCards kpis={analytics?.kpis} />
        <UploadCenter companyId={companyId} onUploaded={() => { refresh(); refreshAudit(); }} />
        <ChartsPanel analytics={analytics} />
        <div className="grid gap-4 lg:grid-cols-3">
          <div className="lg:col-span-2">
            <RecordsTable companyId={companyId} records={records} loading={loading} onChanged={() => { refresh(); refreshAudit(); }} />
          </div>
          <AuditTimeline logs={auditLogs} loading={auditLoading} />
        </div>
      </div>
    </div>
  );
}

