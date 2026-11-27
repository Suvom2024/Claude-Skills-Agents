import json
import time
import urllib.error
import urllib.request
from typing import Any

from scripts.load_config import Config


def get_events(
    config: Config,
) -> list[dict[str, Any]]:
    """Fetch the event log for the configured Softlight project.

    :param config: Project configuration.
    :returns: The list of event payloads, in order.
    :raises urllib.error.HTTPError: If the API returns a non-200 status after retries.
    """
    attempt = 0

    while True:
        try:
            with urllib.request.urlopen(
                urllib.request.Request(
                    f"{config.base_url}/api/projects/{config.project_id}/events",
                    headers={
                        "Content-Type": "application/json",
                        "User-Agent": "claude-code",
                    },
                ),
                timeout=30,
            ) as response:
                return json.loads(response.read())
        except urllib.error.HTTPError as exception:
            if exception.code != 502 or attempt >= 4:
                raise

            time.sleep(2**attempt)

            attempt += 1
