from __future__ import annotations


class DecisionAgent:
    def generate_options(self, prompt: str) -> list[dict[str, str]]:
        # Phase 2 placeholder with deterministic options for integration testing.
        return [
            {"option": "Cut scope", "impact": "Lower delivery risk, reduced feature breadth"},
            {"option": "Move milestone", "impact": "Preserves scope, delays launch"},
            {"option": "Increase staffing", "impact": "Higher cost, potential timeline recovery"},
        ]
