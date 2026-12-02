// Thin wrapper around fetch for the FastAPI backend. All paths are relative
// ("/api/...") and rely on the Vite dev proxy configured in vite.config.js.

async function request(path, options = {}) {
  const res = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const body = await res.json();
      if (typeof body.detail === "string") message = body.detail;
      else if (Array.isArray(body.detail)) message = body.detail.map((d) => d.msg).join(", ");
    } catch {
      // response had no JSON body
    }
    throw new Error(message);
  }
  return res.status === 204 ? null : res.json();
}

export const api = {
  listPlans: () => request("/api/plans"),
  createPlan: (plan) => request("/api/plans", { method: "POST", body: JSON.stringify(plan) }),
  deletePlan: (id) => request(`/api/plans/${id}`, { method: "DELETE" }),

  listMembers: ({ status, q } = {}) => {
    const params = new URLSearchParams();
    if (status) params.set("status", status);
    if (q) params.set("q", q);
    const qs = params.toString();
    return request(`/api/members${qs ? `?${qs}` : ""}`);
  },
  memberStats: () => request("/api/members/stats"),
  createMember: (member) =>
    request("/api/members", { method: "POST", body: JSON.stringify(member) }),
  updateMember: (id, changes) =>
    request(`/api/members/${id}`, { method: "PUT", body: JSON.stringify(changes) }),
  renewMember: (id) => request(`/api/members/${id}/renew`, { method: "POST" }),
  deleteMember: (id) => request(`/api/members/${id}`, { method: "DELETE" }),
};
