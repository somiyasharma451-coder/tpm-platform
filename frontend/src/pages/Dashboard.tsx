import React from "react";
import { useEffect, useState } from "react";

import { apiClient } from "../api/client";
import { AskBar } from "../components/AskBar";
import { BlockerAlert } from "../components/BlockerAlert";
import { MeetingFeed } from "../components/MeetingFeed";
import { ProgramCard } from "../components/ProgramCard";
import { TaskTracker } from "../components/TaskTracker";

type Program = {
  program_id: string;
  program_name: string;
  status: string;
  completed_tasks: number;
  total_tasks: number;
  blocked_items: number;
  velocity: number;
};

type DashboardPayload = {
  generated_at?: string;
  programs: Program[];
  totals: Record<string, number>;
};

export function Dashboard() {
  const [data, setData] = useState<DashboardPayload | null>(null);
  const [error, setError] = useState<string>("");
  const [lastUpdated, setLastUpdated] = useState<string>("");

  useEffect(() => {
    const load = async () => {
      try {
        const payload = (await apiClient.getDashboard()) as DashboardPayload;
        setData(payload);
        setLastUpdated(new Date().toLocaleTimeString());
        setError("");
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load dashboard");
      }
    };

    load();
    const interval = setInterval(load, 15 * 60 * 1000);
    return () => clearInterval(interval);
  }, []);

  if (error) {
    return (
      <main className="dashboard-shell">
        <section className="error-panel">
          <h1>Unable to load dashboard</h1>
          <p>{error}</p>
          <p>Check that backend is running on http://localhost:8000.</p>
        </section>
      </main>
    );
  }

  if (!data) {
    return (
      <main className="dashboard-shell">
        <section className="loading-panel">Loading TPM dashboard...</section>
      </main>
    );
  }

  const healthScore = data.totals.total_tasks
    ? Math.round(((data.totals.total_tasks - (data.totals.blocked ?? 0)) / data.totals.total_tasks) * 100)
    : 0;

  return (
    <main className="dashboard-shell">
      <header className="dashboard-header">
        <div>
          <h1>TPM Intelligence Dashboard</h1>
          <p>Live view of delivery execution, blockers, and program risk signals.</p>
        </div>
        <div className="header-meta">
          <span>Health Score: {healthScore}%</span>
          <span>Updated: {lastUpdated || "just now"}</span>
        </div>
      </header>

      <TaskTracker totals={data.totals} />

      <section className="panel">
        <div className="panel-title-row">
          <h2>GitHub Delivery Insights</h2>
          <span>Live PR and review health</span>
        </div>
        <div className="metric-grid github-metric-grid">
          <article className="metric-card">
            <span>Open PRs</span>
            <strong>{data.totals.open_prs ?? 0}</strong>
          </article>
          <article className="metric-card">
            <span>Merged (24h)</span>
            <strong>{data.totals.merged_prs_24h ?? 0}</strong>
          </article>
          <article className="metric-card">
            <span>Waiting Review</span>
            <strong>{data.totals.prs_waiting_review ?? 0}</strong>
          </article>
          <article className="metric-card">
            <span>CI Failing PRs</span>
            <strong>{data.totals.ci_failing_prs ?? 0}</strong>
          </article>
          <article className="metric-card">
            <span>Stale PRs (24h+)</span>
            <strong>{data.totals.stale_prs_24h ?? 0}</strong>
          </article>
          <article className="metric-card">
            <span>Stale PRs (72h+)</span>
            <strong>{data.totals.stale_prs_72h ?? 0}</strong>
          </article>
          <article className="metric-card">
            <span>Unreviewed Open PRs</span>
            <strong>{data.totals.unreviewed_open_prs ?? 0}</strong>
          </article>
          <article className="metric-card">
            <span>Avg Review Time (hrs)</span>
            <strong>{Number(data.totals.avg_review_time_hours ?? 0).toFixed(1)}</strong>
          </article>
        </div>
      </section>

      <section className="panel">
        <div className="panel-title-row">
          <h2>Program Health</h2>
          <span>{data.programs.length} active programs</span>
        </div>
        <div className="program-grid">
          {data.programs.length === 0 ? (
            <p className="empty-state">No program data found for this Jira query.</p>
          ) : (
            data.programs.map((program) => <ProgramCard key={program.program_id} program={program} />)
          )}
        </div>
      </section>

      <BlockerAlert blocked={data.totals.blocked ?? 0} stalePrs={data.totals.stale_prs ?? 0} />

      <section className="dashboard-two-col">
        <MeetingFeed />
        <AskBar />
      </section>
    </main>
  );
}
