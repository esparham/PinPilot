"""Cache policy for the generated frontend."""

from __future__ import annotations
from pathlib import Path
from typing import Any
from fastapi import Response
from fastapi.staticfiles import StaticFiles

class PinPilotStaticFiles(StaticFiles):
    """Keep HTML fresh while allowing fingerprinted Nuxt assets to cache safely."""

    async def get_response(self, path: str, scope: dict[str, Any]) -> Response:
        response = await super().get_response(path, scope)
        if response.status_code == 200:
            if path.endswith(".html") or not Path(path).suffix:
                # HTML references hashed JS/CSS filenames that change on each build.
                response.headers["Cache-Control"] = "no-store, max-age=0"
            elif path.startswith("_nuxt/"):
                response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
            else:
                response.headers["Cache-Control"] = "no-cache"
        return response
