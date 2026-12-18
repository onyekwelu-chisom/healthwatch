# healthwatch

A small uptime monitor written in Python. It reads a list of websites from a JSON file, checks each one, records the status code and response time, saves every result to a log file, and prints a per-site summary.

## Features

- Validates its config file and reports clear errors
- Handles timeouts, DNS failures and server errors without crashing
- Appends every result to a JSON Lines file
- Bash script that summarises checks, failures and average latency per site
- Automated tests with pytest

## Setup

Requires Python 3.10 or newer and `jq` (for the summary script).

```bash
git clone https://github.com/onyekwelu-chisom/healthwatch.git
cd healthwatch
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

List the sites to monitor in `targets.json`:

```json
[
    {"name": "example", "url": "https://example.com"},
    {"name": "slow-api", "url": "https://httpbin.org/delay/2", "timeout": 3}
]
```

Run one round of checks:

```bash
PYTHONPATH=src python -m healthwatch.cli
```

Run continuously, every 30 seconds (stop with Ctrl+C):

```bash
PYTHONPATH=src python -m healthwatch.cli --interval 30
```

Show a summary of all saved results:

```bash
./scripts/summary.sh
```

Example output:

```
INFO    example UP 200 191.5ms
WARNING httpbin-500 DOWN status 500
WARNING dead-host DOWN [Errno -2] Name or service not known
```

## Tests

```bash
pytest -v
```

## Project structure

```
src/healthwatch/   config.py, checker.py, storage.py, cli.py
scripts/           summary.sh
tests/             pytest tests
targets.json       sites to monitor
```

## Roadmap

FastAPI web service, Docker, PostgreSQL, GitHub Actions CI, cloud deployment.