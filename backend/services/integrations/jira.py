from __future__ import annotations

import os
from datetime import date, datetime, timezone
from typing import Any
from urllib.parse import urlparse

import httpx

DONE_STATUSES = {"done", "closed", "resolved"}
BLOCKED_HINTS = ("blocked", "waiting on", "cannot proceed", "can't proceed", "dependency")


class JiraClient:
    def __init__(self) -> None:
        raw_base_url = os.getenv("JIRA_BASE_URL", "https://somiyasharma451.atlassian.net").strip()
        self.base_url = self._sanitize_base_url(raw_base_url)
        self.email = os.getenv("JIRA_EMAIL", os.getenv("ATLASSIAN_EMAIL", ""))
        self.api_token = os.getenv("JIRA_API_TOKEN", os.getenv("ATLASSIAN_API_TOKEN", ""))
        self.project_key = os.getenv("JIRA_PROJECT_KEY", "KAN")
        self.project_name = os.getenv("JIRA_PROJECT_NAME", "").strip()

    @staticmethod
    def _sanitize_base_url(raw_base_url: str) -> str:
        # Accept either site URL or pasted API endpoint URL.
        parsed = urlparse(raw_base_url)
        if parsed.scheme and parsed.netloc:
            return f"{parsed.scheme}://{parsed.netloc}"
        return raw_base_url.rstrip("/")

    @staticmethod
    def _normalize_status(status_name: str) -> str:
        return status_name.strip().lower().replace(" ", "_")

    @staticmethod
    def _extract_event_ts(raw_updated: str) -> datetime:
        try:
            return datetime.fromisoformat(raw_updated.replace("Z", "+00:00"))
        except ValueError:
            return datetime.now(tz=timezone.utc)

    @staticmethod
    def _is_overdue(due_date: str | None, normalized_status: str) -> bool:
        if not due_date:
            return False
        if normalized_status in DONE_STATUSES:
            return False
        try:
            return date.fromisoformat(due_date) < date.today()
        except ValueError:
            return False

    def fetch_active_work(self) -> list[dict[str, object]]:
        if not self.email or not self.api_token:
            return []

        project_selector = (
            f'project = "{self.project_name}"' if self.project_name else f"project = {self.project_key}"
        )
        jql = f"{project_selector} ORDER BY updated DESC"
        params = {
            "jql": jql,
            "maxResults": 100,
            "fields": "summary,status,assignee,updated,duedate,project",
        }
        endpoint = f"{self.base_url}/rest/api/3/search/jql"

        try:
            with httpx.Client(timeout=15.0) as client:
                response = client.get(endpoint, params=params, auth=(self.email, self.api_token))
                response.raise_for_status()
                issues = response.json().get("issues", [])
        except (httpx.HTTPError, ValueError):
            return []

        normalized_items: list[dict[str, Any]] = []
        for issue in issues:
            key = issue.get("key", "unknown")
            fields = issue.get("fields", {})
            status_name = str((fields.get("status") or {}).get("name", "unknown"))
            normalized_status = self._normalize_status(status_name)
            summary = str(fields.get("summary", ""))
            due_date = fields.get("duedate")
            raw_updated = str(fields.get("updated", ""))
            event_ts = self._extract_event_ts(raw_updated)

            text_blob = f"{summary} {status_name}".lower()
            normalized_items.append(
                {
                    "id": key,
                    "entity_type": "ticket",
                    "event_type": "status_changed",
                    "event_ts": event_ts,
                    "program_id": str((fields.get("project") or {}).get("key", self.project_key)).lower(),
                    "team_id": str((fields.get("assignee") or {}).get("accountId", "unassigned")),
                    "status": normalized_status,
                    "assignee": str((fields.get("assignee") or {}).get("displayName", "Unassigned")),
                    "summary": summary,
                    "text": text_blob,
                    "is_done": normalized_status in DONE_STATUSES,
                    "is_overdue": self._is_overdue(due_date, normalized_status),
                    "is_blocked": any(hint in text_blob for hint in BLOCKED_HINTS),
                }
            )

        return normalized_items

    def debug_connection(self) -> dict[str, object]:
        project_selector = (
            f'project = "{self.project_name}"' if self.project_name else f"project = {self.project_key}"
        )
        jql = f"{project_selector} ORDER BY updated DESC"
        endpoint = f"{self.base_url}/rest/api/3/search/jql"
        token_present = bool(self.api_token)
        email_present = bool(self.email)

        if not token_present or not email_present:
            return {
                "ok": False,
                "reason": "missing_credentials",
                "base_url": self.base_url,
                "project_selector": project_selector,
                "email_present": email_present,
                "token_present": token_present,
            }

        params = {
            "jql": jql,
            "maxResults": 5,
            "fields": "summary,status,project",
        }

        try:
            with httpx.Client(timeout=15.0) as client:
                response = client.get(endpoint, params=params, auth=(self.email, self.api_token))
                payload = response.json()
                issue_count = len(payload.get("issues", [])) if isinstance(payload, dict) else 0
                return {
                    "ok": response.status_code == 200,
                    "status_code": response.status_code,
                    "base_url": self.base_url,
                    "project_selector": project_selector,
                    "issue_count": issue_count,
                    "error_messages": payload.get("errorMessages", []) if isinstance(payload, dict) else [],
                }
        except (httpx.HTTPError, ValueError) as exc:
            return {
                "ok": False,
                "reason": "request_failed",
                "base_url": self.base_url,
                "project_selector": project_selector,
                "error": str(exc),
            }
