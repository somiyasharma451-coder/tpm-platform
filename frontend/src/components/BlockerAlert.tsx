import React from "react";

type BlockerAlertProps = {
  blocked: number;
  stalePrs: number;
};

export function BlockerAlert({ blocked, stalePrs }: BlockerAlertProps) {
  const hasRisk = blocked > 0 || stalePrs > 0;

  return (
    <section className={`risk-panel ${hasRisk ? "risk-panel-high" : "risk-panel-clear"}`}>
      <div className="panel-title-row">
        <h2>Blocker and Dependency Alerts</h2>
        <span>{hasRisk ? "Needs attention" : "No immediate risk"}</span>
      </div>
      <p>{blocked} blocked work items detected from Jira/Slack signals.</p>
      <p>{stalePrs} pull requests have been inactive for more than 48 hours.</p>
    </section>
  );
}
