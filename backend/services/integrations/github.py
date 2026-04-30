from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Any

import httpx


class GitHubClient:
    def __init__(self) -> None:
        self.api_base = os.getenv("GITHUB_API_BASE", "https://api.github.com").rstrip("/")
        self.token = os.getenv("GITHUB_TOKEN", "").strip()
        repos_raw = os.getenv("GITHUB_REPOS", "").strip()
        self.repos = [repo.strip() for repo in repos_raw.split(",") if repo.strip()]

    @staticmethod
    def _to_datetime(raw_value: str | None) -> datetime:
        if not raw_value:
            return datetime.now(tz=timezone.utc)
        try:
            return datetime.fromisoformat(raw_value.replace("Z", "+00:00"))
        except ValueError:
            return datetime.now(tz=timezone.utc)

    def _get_commit_ci_status(self, client: httpx.Client, owner: str, repo: str, sha: str | None) -> str:
        if not sha:
            return "unknown"
        url = f"{self.api_base}/repos/{owner}/{repo}/commits/{sha}/status"
        try:
            response = client.get(url)
        except httpx.HTTPError:
            return "unknown"
        if response.status_code != 200:
            return "unknown"
        state = str(response.json().get("state", "unknown")).lower()
        if state in {"success", "failure", "pending"}:
            return "passing" if state == "success" else ("failing" if state == "failure" else "pending")
        return "unknown"

    def fetch_pr_activity(self) -> list[dict[str, object]]:
        if not self.token or not self.repos:
            return []

        now = datetime.now(tz=timezone.utc)
        headers = {
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {self.token}",
            "X-GitHub-Api-Version": "2022-11-28",
        }

        activities: list[dict[str, Any]] = []
        with httpx.Client(headers=headers, timeout=20.0) as client:
            for full_repo in self.repos:
                if "/" not in full_repo:
                    continue
                owner, repo = full_repo.split("/", 1)
                pulls_url = f"{self.api_base}/repos/{owner}/{repo}/pulls"
                try:
                    pulls_response = client.get(
                        pulls_url,
                        params={"state": "all", "per_page": 50, "sort": "updated", "direction": "desc"},
                    )
                except httpx.HTTPError:
                    continue
                if pulls_response.status_code != 200:
                    continue

                for pr in pulls_response.json():
                    created_at = self._to_datetime(pr.get("created_at"))
                    updated_at = self._to_datetime(pr.get("updated_at"))
                    merged_at = pr.get("merged_at")
                    state = "merged" if merged_at else str(pr.get("state", "unknown")).lower()
                    ci_status = self._get_commit_ci_status(client, owner, repo, (pr.get("head") or {}).get("sha"))
                    requested_reviewers = pr.get("requested_reviewers") or []
                    merged_at_dt = self._to_datetime(merged_at) if merged_at else None
                    review_comments_count = int(pr.get("review_comments", 0) or 0)
                    comments_count = int(pr.get("comments", 0) or 0)

                    activities.append(
                        {
                            "id": f"{full_repo}#{pr.get('number')}",
                            "entity_type": "pull_request",
                            "event_type": state,
                            "event_ts": updated_at,
                            "program_id": repo.lower(),
                            "team_id": owner.lower(),
                            "state": state,
                            "hours_since_activity": round((now - updated_at).total_seconds() / 3600, 2),
                            "ci_status": ci_status,
                            "created_at": created_at,
                            "updated_at": updated_at,
                            "merged_at": merged_at_dt,
                            "repo": full_repo,
                            "title": pr.get("title", ""),
                            "review_activity_count": review_comments_count + comments_count,
                            "requested_reviewers_count": len(requested_reviewers),
                            "is_waiting_review": state == "open" and len(requested_reviewers) > 0,
                        }
                    )

        return activities

    def debug_connection(self) -> dict[str, object]:
        token_len = len(self.token)
        token_prefix = self.token[:4] if self.token else ""

        if not self.token:
            return {
                "ok": False,
                "reason": "missing_token",
                "repos": self.repos,
                "token_len": token_len,
                "token_prefix": token_prefix,
            }
        if not self.repos:
            return {
                "ok": False,
                "reason": "missing_repos",
                "repos": self.repos,
                "token_len": token_len,
                "token_prefix": token_prefix,
            }

        headers = {
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {self.token}",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        with httpx.Client(headers=headers, timeout=20.0) as client:
            full_repo = self.repos[0]
            if "/" not in full_repo:
                return {"ok": False, "reason": "bad_repo_format", "repo": full_repo}
            owner, repo = full_repo.split("/", 1)
            try:
                response = client.get(
                    f"{self.api_base}/repos/{owner}/{repo}/pulls",
                    params={"state": "all", "per_page": 5},
                )
            except httpx.HTTPError as exc:
                return {
                    "ok": False,
                    "reason": "request_failed",
                    "repo": full_repo,
                    "error": str(exc),
                    "token_len": token_len,
                    "token_prefix": token_prefix,
                }
            return {
                "ok": response.status_code == 200,
                "status_code": response.status_code,
                "repo": full_repo,
                "pr_count": len(response.json()) if response.status_code == 200 else 0,
            }
