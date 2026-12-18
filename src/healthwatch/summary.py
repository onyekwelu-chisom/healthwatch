def summarize(results: list[dict]) -> list[dict]:
    """Per-target stats: number of checks, failures and average latency."""
    grouped: dict[str, list[dict]] = {}
    for result in results:
        grouped.setdefault(result["name"], []).append(result)

    summary = []
    for name, rows in sorted(grouped.items()):
        latencies = [r["latency_ms"] for r in rows if r["latency_ms"] is not None]
        summary.append(
            {
                "name": name,
                "checks": len(rows),
                "failures": sum(1 for r in rows if not r["ok"]),
                "avg_latency_ms": round(sum(latencies) / len(latencies), 1)
                if latencies
                else None,
            }
        )
    return summary