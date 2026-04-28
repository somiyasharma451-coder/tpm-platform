import { useEffect, useState } from "react";

import { apiClient } from "../api/client";

type BriefingPayload = {
  briefing_date: string;
  generated_at: string;
  model_provider: string;
  content: string;
};

export function Briefing() {
  const [briefing, setBriefing] = useState<BriefingPayload | null>(null);

  useEffect(() => {
    apiClient.getBriefing().then((result) => setBriefing(result as BriefingPayload));
  }, []);

  if (!briefing) {
    return <div className="p-6">Loading morning briefing...</div>;
  }

  return (
    <section className="p-6 space-y-2">
      <h2 className="text-xl font-semibold">Daily AI Briefing</h2>
      <p className="text-sm text-gray-500">
        {briefing.briefing_date} · {briefing.model_provider}
      </p>
      <article className="whitespace-pre-wrap rounded border p-4 bg-gray-50">{briefing.content}</article>
    </section>
  );
}
