import { useState } from "react";

const today = () => new Date().toISOString().slice(0, 10);

export default function MemberForm({ plans, initial, onSubmit, onCancel }) {
  const [form, setForm] = useState({
    full_name: initial?.full_name ?? "",
    email: initial?.email ?? "",
    phone: initial?.phone ?? "",
    plan_id: initial?.plan_id ?? "",
    start_date: initial?.start_date ?? today(),
  });

  const update = (field) => (e) => setForm({ ...form, [field]: e.target.value });

  async function handleSubmit(e) {
    e.preventDefault();
    const planId = Number(form.plan_id || plans[0]?.id);
    const ok = await onSubmit({ ...form, plan_id: planId });
    if (ok && !initial) {
      setForm({ full_name: "", email: "", phone: "", plan_id: "", start_date: today() });
    }
  }

  return (
    <form className="form" onSubmit={handleSubmit}>
      <label>
        Full name
        <input required value={form.full_name} onChange={update("full_name")} />
      </label>
      <label>
        Email
        <input type="email" required value={form.email} onChange={update("email")} />
      </label>
      <label>
        Phone
        <input value={form.phone} onChange={update("phone")} />
      </label>
      <label>
        Plan
        <select required value={form.plan_id} onChange={update("plan_id")}>
          <option value="" disabled>
            Select a plan
          </option>
          {plans.map((p) => (
            <option key={p.id} value={p.id}>
              {p.name} — {p.price.toFixed(2)}
            </option>
          ))}
        </select>
      </label>
      <label>
        Start date
        <input type="date" required value={form.start_date} onChange={update("start_date")} />
      </label>
      <div className="form-actions">
        <button type="submit" className="primary">
          {initial ? "Save changes" : "Add member"}
        </button>
        {onCancel && (
          <button type="button" onClick={onCancel}>
            Cancel
          </button>
        )}
      </div>
    </form>
  );
}
