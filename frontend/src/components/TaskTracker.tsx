import React from "react";

type TaskTrackerProps = {
  totals: Record<string, number>;
};

export function TaskTracker({ totals }: TaskTrackerProps) {
  const cards = [
    { label: "Total Tasks", value: totals.total_tasks ?? 0 },
    { label: "Completed Today", value: totals.completed_today ?? 0 },
    { label: "Overdue", value: totals.overdue ?? 0 },
    { label: "Blocked", value: totals.blocked ?? 0 },
  ];

  return (
    <section className="metric-grid">
      {cards.map((card) => (
        <article className="metric-card" key={card.label}>
          <span>{card.label}</span>
          <strong>{card.value}</strong>
        </article>
      ))}
    </section>
  );
}
