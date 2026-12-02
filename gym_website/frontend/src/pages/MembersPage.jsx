import { useCallback, useEffect, useState } from "react";
import { api } from "../api.js";
import MemberForm from "../components/MemberForm.jsx";
import StatsBar from "../components/StatsBar.jsx";

export default function MembersPage() {
  const [members, setMembers] = useState([]);
  const [plans, setPlans] = useState([]);
  const [stats, setStats] = useState(null);
  const [filter, setFilter] = useState({ status: "", q: "" });
  const [editing, setEditing] = useState(null); // member being edited, or null
  const [error, setError] = useState("");

  const refresh = useCallback(async () => {
    try {
      const [memberList, statCounts] = await Promise.all([
        api.listMembers(filter),
        api.memberStats(),
      ]);
      setMembers(memberList);
      setStats(statCounts);
      setError("");
    } catch (e) {
      setError(e.message);
    }
  }, [filter]);

  useEffect(() => {
    api.listPlans().then(setPlans).catch((e) => setError(e.message));
  }, []);

  useEffect(() => {
    refresh();
  }, [refresh]);

  async function run(action) {
    try {
      await action();
      await refresh();
      return true;
    } catch (e) {
      setError(e.message);
      return false;
    }
  }

  async function handleSave(data) {
    const ok = await run(() =>
      editing ? api.updateMember(editing.id, data) : api.createMember(data)
    );
    if (ok) setEditing(null);
    return ok;
  }

  function handleDelete(member) {
    if (window.confirm(`Delete ${member.full_name}?`)) run(() => api.deleteMember(member.id));
  }

  return (
    <>
      <StatsBar stats={stats} />
      {error && <div className="error">{error}</div>}

      <section className="card">
        <h2>{editing ? `Edit ${editing.full_name}` : "Add member"}</h2>
        <MemberForm
          key={editing?.id ?? "new"}
          plans={plans}
          initial={editing}
          onSubmit={handleSave}
          onCancel={editing ? () => setEditing(null) : null}
        />
      </section>

      <section className="card">
        <div className="toolbar">
          <h2>Members</h2>
          <input
            placeholder="Search name, email, phone"
            value={filter.q}
            onChange={(e) => setFilter({ ...filter, q: e.target.value })}
          />
          <select
            value={filter.status}
            onChange={(e) => setFilter({ ...filter, status: e.target.value })}
          >
            <option value="">All statuses</option>
            <option value="active">Active</option>
            <option value="expiring">Expiring soon</option>
            <option value="expired">Expired</option>
          </select>
        </div>

        {members.length === 0 ? (
          <p className="muted">No members found.</p>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Name</th>
                <th>Contact</th>
                <th>Plan</th>
                <th>Start</th>
                <th>Ends</th>
                <th>Status</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {members.map((m) => (
                <tr key={m.id}>
                  <td>{m.full_name}</td>
                  <td>
                    {m.email}
                    {m.phone && <div className="muted">{m.phone}</div>}
                  </td>
                  <td>{m.plan_name}</td>
                  <td>{m.start_date}</td>
                  <td>{m.end_date}</td>
                  <td>
                    <span className={`badge ${m.status}`}>{m.status}</span>
                  </td>
                  <td className="actions">
                    <button onClick={() => run(() => api.renewMember(m.id))}>Renew</button>
                    <button onClick={() => setEditing(m)}>Edit</button>
                    <button className="danger" onClick={() => handleDelete(m)}>
                      Delete
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>
    </>
  );
}
