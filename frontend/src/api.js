const BASE = (import.meta.env.VITE_API_URL || "http://127.0.0.1:8000").replace(/\/+$/, "");

async function request(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`${res.status}: ${text}`);
  }
  return res.json();
}

const post = (path, body) =>
  request(path, { method: "POST", body: JSON.stringify(body) });

export const api = {
  protocols: () => request("/protocols"),
  doses: () => request("/doses"),
  biomarkers: () => request("/biomarkers"),
  checkIns: () => request("/check-ins"),
  phases: () => request("/phases"),
  adherence: () => request("/adherence"),
  logDose: (protocol_id, note = "") => post("/doses", { protocol_id, note }),
  saveCheckIn: (body) => post("/check-ins", body),
  addBiomarker: (body) => post("/biomarkers", body),
};