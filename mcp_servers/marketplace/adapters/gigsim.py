from __future__ import annotations

import os


class GigSimAdapter:
    """HTTP boundary for the provided GigSim starter kit.

    The starter kit was not supplied with this workspace, so requests are deliberately not
    guessed. Configure the kit's documented base URL and token before using this adapter.
    """

    def __init__(self, base_url: str | None = None, token: str | None = None) -> None:
        self.base_url = (base_url or os.getenv("GIGSIM_BASE_URL", "")).rstrip("/")
        self.token = token or os.getenv("GIGSIM_API_TOKEN", "")

    @property
    def configured(self) -> bool:
        return bool(self.base_url and self.token)

    def require_configured(self) -> None:
        if not self.configured:
            raise RuntimeError(
                "GigSim is not configured. Set GIGSIM_BASE_URL and GIGSIM_API_TOKEN using "
                "the supplied simulator's documented interface."
            )
