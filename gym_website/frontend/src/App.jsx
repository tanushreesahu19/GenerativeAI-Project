import { useState } from "react";
import MembersPage from "./pages/MembersPage.jsx";
import PlansPage from "./pages/PlansPage.jsx";

const TABS = {
  members: { label: "Members", Component: MembersPage },
  plans: { label: "Plans", Component: PlansPage },
};

export default function App() {
  const [tab, setTab] = useState("members");
  const { Component } = TABS[tab];

  return (
    <div className="app">
      <header className="header">
        <h1>💪 Gym Membership Manager</h1>
        <nav>
          {Object.entries(TABS).map(([key, { label }]) => (
            <button
              key={key}
              className={key === tab ? "tab active" : "tab"}
              onClick={() => setTab(key)}
            >
              {label}
            </button>
          ))}
        </nav>
      </header>
      <main>
        <Component />
      </main>
    </div>
  );
}
