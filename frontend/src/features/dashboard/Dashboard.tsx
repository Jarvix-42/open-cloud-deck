import { useQuery } from "@tanstack/react-query";
import {
  Activity,
  ArrowUpRight,
  Boxes,
  Check,
  CircleAlert,
  CloudCog,
  Cpu,
  PlugZap,
  RefreshCw,
  Server,
  ShieldCheck,
} from "lucide-react";

import { api, ApiError } from "../../api/client";
import type { Ec2Instance } from "../../api/types";
import { AppShell } from "../../components/AppShell";

function stateClass(state: string) {
  return state.toLowerCase().replaceAll(" ", "-");
}

function EmptyConnection({ error }: { error: Error | null }) {
  const detail =
    error instanceof ApiError && error.code === "network_error"
      ? "Start the FastAPI service to connect this dashboard."
      : "Configure the AWS credential chain or an assumable IAM role to discover resources.";
  return (
    <section className="connection-card" aria-labelledby="connection-title">
      <div className="connection-icon">
        <CloudCog size={22} aria-hidden="true" />
      </div>
      <div>
        <span className="eyebrow">One-time setup</span>
        <h2 id="connection-title">Connect your first AWS account</h2>
        <p>{detail}</p>
      </div>
      <button type="button">
        View setup guide
        <ArrowUpRight size={16} aria-hidden="true" />
      </button>
    </section>
  );
}

function InstanceRows({ instances }: { instances: Ec2Instance[] }) {
  if (instances.length === 0) {
    return (
      <tr>
        <td className="empty-table" colSpan={6}>
          No EC2 instances found in this region.
        </td>
      </tr>
    );
  }
  return instances.slice(0, 6).map((instance) => (
    <tr key={instance.instance_id}>
      <td>
        <div className="resource-name">
          <span className="resource-icon">
            <Server size={15} aria-hidden="true" />
          </span>
          <div>
            <strong>{instance.name}</strong>
            <code>{instance.instance_id}</code>
          </div>
        </div>
      </td>
      <td>
        <span className={`state-badge ${stateClass(instance.state)}`}>
          <span />
          {instance.state}
        </span>
      </td>
      <td>{instance.instance_type}</td>
      <td>{instance.availability_zone}</td>
      <td>{instance.private_ip ?? "—"}</td>
      <td>
        <button className="row-action" type="button" aria-label={`Open ${instance.name}`}>
          <ArrowUpRight size={16} />
        </button>
      </td>
    </tr>
  ));
}

export function Dashboard() {
  const healthQuery = useQuery({ queryKey: ["health"], queryFn: api.health, retry: 1 });
  const pluginQuery = useQuery({ queryKey: ["plugins"], queryFn: api.plugins, retry: 1 });
  const instanceQuery = useQuery({
    queryKey: ["ec2-instances"],
    queryFn: () => api.ec2Instances(),
    retry: false,
  });

  const instances = instanceQuery.data?.items ?? [];
  const running = instances.filter((instance) => instance.state === "running").length;
  const stopped = instances.filter((instance) => instance.state === "stopped").length;
  const region = instanceQuery.data?.region ?? "ap-south-1";

  return (
    <AppShell apiOnline={healthQuery.isSuccess} region={region}>
      <div className="page-content">
        <div className="page-heading">
          <div>
            <span className="eyebrow">Infrastructure overview</span>
            <h1>Good evening, Jarvix.</h1>
            <p>See what is running, what changed, and what needs attention.</p>
          </div>
          <button
            className="refresh-button"
            type="button"
            onClick={() => void instanceQuery.refetch()}
            disabled={instanceQuery.isFetching}
          >
            <RefreshCw className={instanceQuery.isFetching ? "spinning" : ""} size={16} />
            Refresh
          </button>
        </div>

        {instanceQuery.isError && <EmptyConnection error={instanceQuery.error} />}

        <section className="stat-grid" aria-label="Cloud summary">
          <article className="stat-card">
            <div className="stat-icon green"><Server size={18} /></div>
            <div className="stat-copy"><span>EC2 instances</span><strong>{instances.length}</strong></div>
            <span className="stat-detail positive"><Check size={13} /> {running} running</span>
          </article>
          <article className="stat-card">
            <div className="stat-icon violet"><Boxes size={18} /></div>
            <div className="stat-copy"><span>Installed plugins</span><strong>{pluginQuery.data?.count ?? 0}</strong></div>
            <span className="stat-detail">Extensible core</span>
          </article>
          <article className="stat-card">
            <div className="stat-icon amber"><Cpu size={18} /></div>
            <div className="stat-copy"><span>Stopped resources</span><strong>{stopped}</strong></div>
            <span className="stat-detail">Potential savings</span>
          </article>
          <article className="stat-card">
            <div className="stat-icon blue"><ShieldCheck size={18} /></div>
            <div className="stat-copy"><span>Safety posture</span><strong>Safe</strong></div>
            <span className="stat-detail positive"><Check size={13} /> Writes protected</span>
          </article>
        </section>

        <div className="content-grid">
          <section className="panel resource-panel">
            <div className="panel-heading">
              <div><span className="eyebrow">Compute</span><h2>EC2 instances</h2></div>
              <button type="button">View all <ArrowUpRight size={14} /></button>
            </div>
            <div className="table-scroll">
              <table>
                <thead><tr><th>Instance</th><th>State</th><th>Type</th><th>Zone</th><th>Private IP</th><th /></tr></thead>
                <tbody>
                  {instanceQuery.isLoading ? (
                    <tr><td className="empty-table" colSpan={6}>Discovering EC2 resources…</td></tr>
                  ) : (
                    <InstanceRows instances={instances} />
                  )}
                </tbody>
              </table>
            </div>
          </section>

          <aside className="panel activity-panel">
            <div className="panel-heading">
              <div><span className="eyebrow">Audit trail</span><h2>Recent activity</h2></div>
              <Activity size={17} />
            </div>
            <div className="activity-list">
              <div className="activity-empty">
                <span><CircleAlert size={19} /></span>
                <strong>No operations recorded</strong>
                <p>Audited AWS actions will appear here as the platform runs them.</p>
              </div>
            </div>
          </aside>
        </div>

        <section className="plugin-strip">
          <div className="plugin-icon"><PlugZap size={20} /></div>
          <div><strong>Plugin-first foundation</strong><p>EC2 is registered through the same contract future Route 53, ECS, S3, and Lambda plugins will use.</p></div>
          <span>Phase 1</span>
        </section>
      </div>
    </AppShell>
  );
}

