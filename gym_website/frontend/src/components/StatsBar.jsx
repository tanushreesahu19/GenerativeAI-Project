const ITEMS = [
  { key: "total", label: "Total members" },
  { key: "active", label: "Active" },
  { key: "expiring", label: "Expiring in 7 days" },
  { key: "expired", label: "Expired" },
];

export default function StatsBar({ stats }) {
  return (
    <div className="stats">
      {ITEMS.map(({ key, label }) => (
        <div key={key} className={`stat ${key}`}>
          <div className="stat-value">{stats ? stats[key] : "–"}</div>
          <div className="stat-label">{label}</div>
        </div>
      ))}
    </div>
  );
}
