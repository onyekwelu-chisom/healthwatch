import argparse
import logging
import sys
import time

from healthwatch.checker import check
from healthwatch.config import ConfigError, load_targets
from healthwatch.storage import append_result

logger =logging.getLogger("healthwatch")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Check whether your services are up.")
    parser.add_argument("--config", default="targets.json", help="targets file")
    parser.add_argument("--output", default="data/results.jsonl", help="results file")
    parser.add_argument("--interval", type=float, default=None, help="seconds between checks (leave out to run once)")
    return parser.parse_args()


def run_once(config_path: str, output_path: str) -> None:
    targets = load_targets(config_path)
    for target in targets:
        result = check(target)
        append_result(result, output_path)
        if result.ok:
            logger.info("%s UP %s %sms", result.name, result.status_code, result.latency_ms)
        else:
            reason = result.error or f"status {result.status_code}"
            logger.warning("%s DOWN %s", result.name, reason)


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)-7s %(message)s",
    )
    logging.getLogger("httpx").setLevel(logging.WARNING)
    args = parse_args()

    try:
        while True:
            run_once(args.config, args.output)
            if args.interval is None:
                break
            time.sleep(args.interval)
    except ConfigError as e:
        logger.error("Config problem: %s", e)
        sys.exit(1)
    except KeyboardInterrupt:
        logger.info("Stopped by user")


if __name__ == "__main__":
    main()