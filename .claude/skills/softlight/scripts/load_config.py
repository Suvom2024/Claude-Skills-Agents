from __future__ import annotations

import dataclasses
import functools
import json
import os
import pathlib
import tempfile
import threading
from typing import Any


@dataclasses.dataclass
class _Artifacts:
    """Local artifacts produced by workflows. Shared across workflow runs in the same process.

    :ivar prd_dir: Directory containing all collected requirements.
    :ivar prototype_dir: Path to the generated prototype, if any.
    """

    prd_dir: pathlib.Path | None = None
    prototype_dir: pathlib.Path | None = None


@dataclasses.dataclass
class Config:
    """Mutable configuration that is preserved across ``claude`` invocations.

    :ivar artifacts: Local artifacts produced by workflows (e.g., the PRD path).
    :ivar base_url: Base URL of the Softlight backend.
    :ivar claude_sessions: Map from app-level session id to the Claude Code session uuid backing it.
    :ivar lock: Lock guarding concurrent modification of the configuration.
    :ivar project_id: The Softlight project id this configuration is scoped to.
    :ivar transcripts: Per-session Claude Code message history keyed by session id.
    """

    artifacts: _Artifacts
    base_url: str
    claude_sessions: dict[str, str]
    lock: threading.Lock
    project_id: str
    temp_dir: pathlib.Path
    transcripts: dict[str, list[dict[str, Any]]]


@functools.cache
def load_config(project_id: str) -> Config:
    """Load and cache the :class:`Config` for the given project id.

    Reads the plugin's Softlight config to discover the Softlight base URL and constructs a
    fresh, thread-safe :class:`Config`. Results are memoised so repeated calls within the same
    process share the same lock and transcript store.

    :param project_id: The Softlight project this configuration is scoped to.
    :returns: The :class:`Config` instance for ``project_id``.
    """
    config_json_path = pathlib.Path(__file__).resolve().parents[3] / "softlight.config.json"
    config_json = json.loads(config_json_path.read_text())

    base_url = os.environ.get("SOFTLIGHT_BASE_URL") or config_json["baseUrl"]
    base_url = base_url.rstrip("/")

    temp_dir = pathlib.Path(tempfile.gettempdir()) / "softlight" / project_id
    temp_dir.mkdir(parents=True, exist_ok=True)

    return Config(
        artifacts=_Artifacts(),
        base_url=base_url,
        lock=threading.Lock(),
        project_id=project_id,
        claude_sessions={},
        temp_dir=temp_dir,
        transcripts={},
    )
