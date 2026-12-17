#!/usr/bin/env bash
set -euo pipefail

FILE="${1:-data/results.jsonl}"

if [[ ! -f "$FILE" ]]; then
    echo "Error: results file not found: $FILE" >&2
    exit 1
fi

{
    printf 'TARGET\tCHECKS\tFAILS\tAVG_MS\n'
    jq -rs '
        group_by(.name)[]
        | . as $rows
        | ($rows | map(.latency_ms | select(. != null))) as $lat
        | [
            $rows[0].name,
            ($rows | length),
            ($rows | map(select(.ok | not)) | length),
            (if ($lat | length) > 0
                then (($lat | add) / ($lat | length) | . * 10 | round / 10)
                else "n/a" end)
          ]
        | @tsv
    ' "$FILE"
} | column -t -s $'\t'