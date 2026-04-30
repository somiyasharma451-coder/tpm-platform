import React from "react";

type ProgramProps = {
  program: {
    program_name: string;
    status: string;
    completed_tasks: number;
    total_tasks: number;
    blocked_items: number;
    velocity: number;
  };
};

export function ProgramCard({ program }: ProgramProps) {
  const safeTotal = program.total_tasks || 1;
  const completionPercent = Math.round((program.completed_tasks / safeTotal) * 100);

  return (
    <article className="program-card">
      <div className="program-head">
        <h3>{program.program_name}</h3>
        <span className={`status-pill status-${program.status.replace("_", "-")}`}>{program.status}</span>
      </div>
      <div className="program-progress-row">
        <span>
          {program.completed_tasks}/{program.total_tasks} tasks
        </span>
        <span>{completionPercent}%</span>
      </div>
      <div className="progress-track">
        <div className="progress-fill" style={{ width: `${completionPercent}%` }} />
      </div>
      <div className="program-foot">
        <span>Blocked: {program.blocked_items}</span>
        <span>Velocity: {program.velocity.toFixed(2)}x</span>
      </div>
    </article>
  );
}
