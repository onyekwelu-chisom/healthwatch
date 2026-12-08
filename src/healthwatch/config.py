import json
from dataclasses import dataclass


class ConfigError(Exception):
    """Raised when the config file is missing or invalid."""
    
    
@dataclass
class Target:
    name: str
    url: str
    timeout: float = 5.0


def load_targets(path: str) -> list[Target]:
    """Load targets from a JSON file."""
    try:
        with open(path) as f:
            data = json.load(f)

    except FileNotFoundError as e:
        raise ConfigError(f"Config file not found: {path}") from e
    
    except json.JSONDecodeError as e:
        raise ConfigError(f"Invalid JSON in config file: {path}") from e

    if not isinstance(data, list):
        raise ConfigError("config must be a list of targets")

    targets = []

    for index, entry in enumerate(data):
        if not isinstance(entry, dict):
            raise ConfigError(
                f"Entry {index + 1} must be an object with name and url"
            )
        if "name" not in entry or "url" not in entry:
            raise ConfigError(
                f"Entry {index + 1} is missing name or url"
            )
        target = Target(
            name=entry["name"],
            url=entry["url"],
            timeout=entry.get("timeout", 5.0)
        )

        targets.append(target)

    return targets