import React from "react";

export function MeetingFeed() {
  return (
    <section className="panel">
      <div className="panel-title-row">
        <h2>Meeting Intelligence</h2>
        <span>Latest summaries</span>
      </div>
      <ul className="simple-list">
        <li>Roadmap sync: team committed to lock scope by end of week.</li>
        <li>Action item: dependency owner to confirm API contract this sprint.</li>
        <li>Risk note: integration timeline still depends on external review.</li>
      </ul>
    </section>
  );
}
