const BASE = "/api";

function authHeaders(): HeadersInit {
  const t = localStorage.getItem("token");
  const h: Record<string, string> = { "Content-Type": "application/json" };
  if (t) h.Authorization = `Bearer ${t}`;
  return h;
}

export async function register(email: string, password: string) {
  const r = await fetch(`${BASE}/auth/register`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password, timezone: Intl.DateTimeFormat().resolvedOptions().timeZone || "UTC" }),
  });
  if (!r.ok) throw new Error(await r.text());
  return r.json() as Promise<{ access_token: string }>;
}

export async function login(email: string, password: string) {
  const r = await fetch(`${BASE}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  if (!r.ok) throw new Error(await r.text());
  return r.json() as Promise<{ access_token: string }>;
}

export async function getPath(slug: string) {
  const r = await fetch(`${BASE}/learn/paths/${slug}`, { headers: authHeaders() });
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

export async function submitStep(stepId: number, answer: object, clientStartedAtMs?: number) {
  const r = await fetch(`${BASE}/progress/steps/${stepId}/submit`, {
    method: "POST",
    headers: authHeaders(),
    body: JSON.stringify({ answer, client_started_at_ms: clientStartedAtMs }),
  });
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

export async function getStats() {
  const r = await fetch(`${BASE}/progress/stats`, { headers: authHeaders() });
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}
