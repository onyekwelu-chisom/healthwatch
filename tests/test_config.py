import json

import pytest

from healthwatch.config import ConfigError, Target, load_targets


def write_json(path, content):
    path.write_text(json.dumps(content))


def test_valid_config(tmp_path):
    config = tmp_path / "targets.json"
    write_json(config, [
        {"name": "example", "url": "https://www.example.com"},
    ])

    targets = load_targets(str(config))

    assert targets == [Target(name="example", url="https://www.example.com", timeout=5.0)]


def test_timeout_can_be_overridden(tmp_path):
    config = tmp_path / "targets.json"
    write_json(config, [
        {"name": "slow", "url": "https://www.slow.example", "timeout": 30.0},
    ])

    targets = load_targets(str(config))

    assert targets[0].timeout == 30.0


def test_missing_file_raises_config_error(tmp_path):
    with pytest.raises(ConfigError, match="not found"):
        load_targets(str(tmp_path / "nope.json"))


def test_invalid_json_raises_config_error(tmp_path):
    config = tmp_path / "bad.json"
    config.write_text("this is not json")

    with pytest.raises(ConfigError, match="Invalid JSON"):
        load_targets(str(config))


def test_top_level_must_be_a_list(tmp_path):
    config = tmp_path / "targets.json"
    write_json(config, {"name": "x", "url": "y"})

    with pytest.raises(ConfigError, match="list"):
        load_targets(str(config))


def test_entry_missing_url_raises_config_error(tmp_path):
    config = tmp_path / "targets.json"
    write_json(config, [{"name": "no-url"}])

    with pytest.raises(ConfigError, match="Entry 1"):
        load_targets(str(config))