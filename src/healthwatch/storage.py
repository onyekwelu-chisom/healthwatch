import json
import logging
from dataclasses import asdict
from pathlib import Path

from healthwatch.checker import CheckResult

logger = logging.getLogger(__name__)


def append_result(result: CheckResult, path: str) -> None:
    """Add one result as a single line at the end of the file."""
    file_path = Path(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    with open(file_path, "a") as f:
        f.write(json.dumps(asdict(result)) + "\n")


def load_results(path: str) -> list[dict]:
    """Read all saved results. Skips lines that are corrupted."""
    file_path = Path(path)
    if not file_path.exists():
        return []

    results = []
    with open(file_path) as f:
        for line_number, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                results.append(json.loads(line))
            except json.JSONDecodeError:
                logger.warning(
                    "Skipping corrupted line %d in %s: %s",
                    line_number,
                    path,
                    line,
                )
    return results