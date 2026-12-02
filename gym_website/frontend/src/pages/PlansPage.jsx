import { useEffect, useState } from "react";
import { api } from "../api.js";

const EMPTY_PLAN = { name: "", duration_months: 1, price: 0 };

export default function PlansPage() {
  const [plans, setPlans] = useState([]);
  const [form, setForm] = useState(EMPTY_PLAN);
  const [error, setError] = useState("");

  const refresh = () =>
    api
      .listPlans()
      .then((p) => {
        setPlans(p);
        setError("");
      })
      .catch((e) => setError(e.message));

  useEffect(() => {
    refresh();
  }, []);

  async function handleSubmit(e) {
    e.preventDefault();
    try {
      await api.createPlan({
        ...form,
        duration_months: Number(form.duration_months),
        price: Number(form.price),
      });
      setForm(EMPTY_PLAN);
      refresh();
    } catch (err) {
      setError(err.message);
    }
  }

  async function handleDelete(plan) {
    if (!window.confirm(`Delete plan "${plan.name}"?`)) return;
    try {
      await api.deletePlan(plan.id);
      refresh();
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <>
      {error && <div className="error">{error}</div>}

      <section className="card">
        <h2>Add plan</h2>
        <form className="form" onSubmit={handleSubmit}>
          <label>
            Name
            <input
              required
              value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })}
            />
          </label>
          <label>
            Duration (months)
            <input
              type="number"
              min="1"
              required
              value={form.duration_months}
              onChange={(e) => setForm({ ...form, duration_months: e.target.value })}
            />
          </label>
          <label>
            Price
            <input
              type="number"
              min="0"
              step="0.01"
              required
              value={form.price}
              onChange={(e) => setForm({ ...form, price: e.target.value })}
            />
          </label>
          <div className="form-actions">
            <button type="submit" className="primary">Add plan</button>
          </div>
        </form>
      </section>

      <section className="card">
        <h2>Plans</h2>
        <table>
          <thead>
            <tr>
              <th>Name</th>
              <th>Duration</th>
              <th>Price</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {plans.map((p) => (
              <tr key={p.id}>
                <td>{p.name}</td>
                <td>
                  {p.duration_months} month{p.duration_months > 1 ? "s" : ""}
                </td>
                <td>{p.price.toFixed(2)}</td>
                <td className="actions">
                  <button className="danger" onClick={() => handleDelete(p)}>
                    Delete
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </>
  );
}
