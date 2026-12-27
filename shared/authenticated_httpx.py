"""Local-safe HTTP client with optional GCP IAM identity token authentication."""

from __future__ import annotations

import os
import subprocess
from urllib.parse import urlparse

import httpx

DEFAULT_TIMEOUT = 600.0
LOCAL_HOSTS = {"localhost", "127.0.0.1", "0.0.0.0"}


def create_authenticated_client(
    remote_service_url: str,
    timeout: float = DEFAULT_TIMEOUT,
) -> httpx.AsyncClient:
    """Return a plain AsyncClient locally; attach GCP IAM auth only when enabled."""
    parsed_url = urlparse(remote_service_url)
    enable_gcp_auth = os.environ.get("ENABLE_GCP_AUTH", "false").lower() == "true"
    if not enable_gcp_auth or parsed_url.hostname in LOCAL_HOSTS:
        return httpx.AsyncClient(follow_redirects=True, timeout=timeout)

    class _IdentityTokenAuth(httpx.Auth):
        def __init__(self, url: str) -> None:
            parsed = urlparse(url)
            self.root_url = f"{parsed.scheme}://{parsed.netloc}"
            self.token: str | None = None

        def _fetch_token(self) -> str | None:
            try:
                from google.auth.exceptions import DefaultCredentialsError
                from google.auth.transport.requests import Request
                from google.oauth2.id_token import fetch_id_token_credentials

                credentials = fetch_id_token_credentials(audience=self.root_url)
                credentials.refresh(Request())
                if credentials.token:
                    return str(credentials.token)
            except (ImportError, DefaultCredentialsError):
                pass
            try:
                return (
                    subprocess.check_output(
                        ["gcloud", "auth", "print-identity-token", "-q"],
                        stderr=subprocess.DEVNULL,
                    )
                    .decode()
                    .strip()
                )
            except (subprocess.SubprocessError, FileNotFoundError):
                return None

        def auth_flow(self, request: httpx.Request):
            if not self.token:
                self.token = self._fetch_token()
            if self.token:
                request.headers["Authorization"] = f"Bearer {self.token}"
            yield request

    return httpx.AsyncClient(
        auth=_IdentityTokenAuth(remote_service_url),
        follow_redirects=True,
        timeout=timeout,
    )
