import { NavLink, Outlet } from "react-router-dom";
import { useState } from "react";
import { ArchitectureModal } from "./ArchitectureModal";

const links = [
  { to: "/", label: "Dashboard" },
  { to: "/pipeline", label: "Pipeline Monitor" },
  { to: "/warehouse", label: "Warehouse Explorer" },
  { to: "/analytics", label: "Analytics" },
  { to: "/quality", label: "Data Quality" },
];

export function Layout() {
  const [archOpen, setArchOpen] = useState(false);
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="sidebar-brand">
          <h1>Mini E-Commerce Data Pipeline</h1>
          <span>Local demo · JSON “warehouse”</span>
        </div>
        {links.map((l) => (
          <NavLink key={l.to} to={l.to} end={l.to === "/"} className={({ isActive }) => `nav-link${isActive ? " active" : ""}`}>
            {l.label}
          </NavLink>
        ))}
      </aside>
      <div className="main">
        <header className="top-banner">
          <div>
            <h2>Mini E-Commerce Data Pipeline Demo</h2>
            <p>
              Presentation-ready view of ingestion, orchestration, dimensional modeling, marts, and observability —
              all file-backed and runnable without Docker or Postgres.
            </p>
          </div>
          <div className="banner-actions">
            <button type="button" className="btn btn-ghost-light" onClick={() => setArchOpen(true)}>
              Architecture
            </button>
          </div>
        </header>
        <div className="content">
          <Outlet />
        </div>
      </div>
      <ArchitectureModal open={archOpen} onClose={() => setArchOpen(false)} />
    </div>
  );
}
