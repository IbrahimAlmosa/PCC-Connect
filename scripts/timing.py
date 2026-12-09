"""Small HTTP timing probe for a deployed PCC Connect base URL.

This does not create the Table J-2 data set or prove NFR-04. It is a
repeatable smoke measurement; use a separate approved load test for release
evidence. Example: python scripts/timing.py https://PCC Connect.example.org
"""
from __future__ import annotations

import statistics
import sys
import time
import urllib.error
import urllib.request


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python scripts/timing.py BASE_URL", file=sys.stderr)
        return 2
    base = sys.argv[1].rstrip("/")
    if not base.startswith("https://"):
        print("Use the deployed HTTPS base URL.", file=sys.stderr)
        return 2

    samples = []
    for path in ("/healthz", "/"):
        durations = []
        for _ in range(5):
            request = urllib.request.Request(base + path, headers={"User-Agent": "PCC Connect timing probe"})
            started = time.perf_counter()
            try:
                with urllib.request.urlopen(request, timeout=15) as response:
                    body = response.read(4096)
                    status = response.status
            except (urllib.error.URLError, TimeoutError) as exc:
                print(f"{path}: request failed: {exc}", file=sys.stderr)
                return 1
            elapsed = time.perf_counter() - started
            durations.append(elapsed)
            if status != 200 or (path == "/healthz" and b"ok" not in body.lower()):
                print(f"{path}: unexpected response status/body ({status})", file=sys.stderr)
                return 1
        samples.extend(durations)
        print(f"{path}: 5 requests; max={max(durations):.3f}s; mean={statistics.mean(durations):.3f}s")
    print(f"10 requests; max={max(samples):.3f}s; median={statistics.median(samples):.3f}s")
    print("Smoke timing only: this is not a Table J-2 load test or release sign-off.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
