from __future__ import annotations

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

bearer_scheme = HTTPBearer(auto_error=False)


def require_google_oauth(credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)) -> str:
    # Placeholder for Google OAuth token validation.
    if credentials is None or not credentials.credentials:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing auth token")
    return credentials.credentials
