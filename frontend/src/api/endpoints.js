import api from "./client.js";

export async function login(username, password) {
  const { data } = await api.post("/auth/login", { username, password });
  return data;
}

export async function me() {
  const { data } = await api.get("/auth/me");
  return data;
}

export async function listCompanies() {
  const { data } = await api.get("/companies");
  return data;
}

export async function createCompany(payload) {
  const { data } = await api.post("/companies", payload);
  return data;
}

export async function upload(sourceType, companyId, file) {
  const form = new FormData();
  form.append("company_id", companyId);
  form.append("file", file);
  const { data } = await api.post(`/upload/${sourceType}`, form, {
    headers: { "Content-Type": "multipart/form-data" }
  });
  return data;
}

export async function getAnalytics(companyId) {
  const { data } = await api.get("/analytics", { params: { company_id: companyId } });
  return data;
}

export async function listRecords(companyId, params = {}) {
  const { data } = await api.get("/records", { params: { company_id: companyId, ...params } });
  return data;
}

export async function approveRecord(companyId, recordId) {
  const { data } = await api.patch(`/records/${recordId}/approve`, { company_id: companyId });
  return data;
}

export async function rejectRecord(companyId, recordId) {
  const { data } = await api.patch(`/records/${recordId}/reject`, { company_id: companyId });
  return data;
}

export async function editRecord(companyId, recordId, patch) {
  const { data } = await api.patch(`/records/${recordId}/edit`, { company_id: companyId, ...patch });
  return data;
}

export async function listAuditLogs(companyId, params = {}) {
  const { data } = await api.get("/audit-logs", { params: { company_id: companyId, ...params } });
  return data;
}

