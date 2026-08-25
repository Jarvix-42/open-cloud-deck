import {
  Activity,
  Boxes,
  Cloud,
  Database,
  Gauge,
  HardDrive,
  PlugZap,
  Server,
  Settings,
  ShieldCheck,
} from "lucide-react";
import type { ReactNode } from "react";

type AppShellProps = {
  children: ReactNode;
  apiOnline: boolean;
  region: string;
};

const navigation = [
  { label: "Overview", icon: Gauge, active: true },
  { label: "Applications", icon: Boxes },
  { label: "EC2", icon: Server },
  { label: "ECS & ECR", icon: Cloud },
  { label: "Storage", icon: HardDrive },
  { label: "Databases", icon: Database },
  { label: "Observability", icon: Activity },
  { label: "Plugins", icon: PlugZap },
];

export function AppShell({ children, apiOnline, region }: AppShellProps) {
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark" aria-hidden="true">
            <span />
            <span />
            <span />
          </div>
          <div>
            <strong>OpenCloudDeck</strong>
            <small>Developer control plane</small>
          </div>
        </div>

        <nav aria-label="Primary navigation">
          <p className="nav-label">Workspace</p>
          {navigation.map(({ label, icon: Icon, active }) => (
            <button className={`nav-item${active ? " active" : ""}`} key={label} type="button">
              <Icon size={17} aria-hidden="true" />
              <span>{label}</span>
              {label === "Plugins" && <span className="nav-beta">SDK</span>}
            </button>
          ))}
        </nav>

        <div className="sidebar-footer">
          <div className="security-note">
            <ShieldCheck size={17} aria-hidden="true" />
            <div>
              <strong>Secure mode</strong>
              <span>Mutations off by default</span>
            </div>
          </div>
          <button className="nav-item" type="button">
            <Settings size={17} aria-hidden="true" />
            <span>Settings</span>
          </button>
        </div>
      </aside>

      <div className="page-column">
        <header className="topbar">
          <div className="environment-switcher">
            <span className="environment-dot" />
            <span>Personal workspace</span>
            <kbd>⌄</kbd>
          </div>
          <div className="topbar-actions">
            <span className="region-pill">{region}</span>
            <span className={`api-state${apiOnline ? " online" : ""}`}>
              <span />
              API {apiOnline ? "online" : "offline"}
            </span>
            <button className="avatar" type="button" aria-label="Open account menu">
              J
            </button>
          </div>
        </header>
        <main>{children}</main>
      </div>
    </div>
  );
}

