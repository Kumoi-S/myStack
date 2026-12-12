"""Print the models and reasoning levels reported by Magpie."""

import json
import shutil
import subprocess
import sys
from http.client import HTTPException
from urllib.request import urlopen


def main() -> int:
    magpie = shutil.which("magpie")
    if magpie is None:
        print("Error: magpie was not found on PATH.", file=sys.stderr)
        return 1

    try:
        result = subprocess.run(
            [magpie, "status", "--json"],
            stdout=subprocess.PIPE,
            check=True,
            timeout=10,
        )
        status = json.loads(result.stdout)
        url = status.get("url") if isinstance(status, dict) else None
        if not isinstance(url, str) or not url.strip():
            raise ValueError("magpie status did not report a service URL")

        with urlopen(f"{url.strip().rstrip('/')}/v1/models", timeout=10) as response:
            models = json.load(response)["data"]

        if not isinstance(models, list) or not models:
            raise ValueError("Magpie returned no model list")
        rows = []
        for model in models:
            model_id = model["id"]
            levels = model.get("reasoning_levels")
            if not isinstance(model_id, str) or not model_id.strip():
                raise ValueError("Magpie returned a missing model ID")
            if levels is not None and (not isinstance(levels, list)
                                       or not all(isinstance(level, str) for level in levels)):
                raise ValueError(f"Invalid reasoning levels for {model_id}")
            rows.append((model_id, "/".join(levels) if levels else "none"))
        width = max((len(model_id) for model_id, _ in rows), default=0)
    except (subprocess.SubprocessError, OSError, HTTPException, ValueError, KeyError, TypeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    for model_id, levels in rows:
        print(f"{model_id:<{width}}  {levels}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
