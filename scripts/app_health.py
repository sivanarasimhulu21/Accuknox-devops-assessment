#!/usr/bin/env python3
"""Report whether an application is UP or DOWN from its HTTP status code."""
import argparse
import logging
import sys
import time

import requests


def check(url, timeout, verify):
    try:
        r = requests.get(url, timeout=timeout, verify=verify)
    except requests.RequestException as e:
        return False, type(e).__name__
    ms = r.elapsed.total_seconds() * 1000
    return 200 <= r.status_code < 400, f"HTTP {r.status_code} in {ms:.0f} ms"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("url")
    p.add_argument("--timeout", type=float, default=5)
    p.add_argument("--retries", type=int, default=3)
    p.add_argument("--cacert", help="CA file for a self-signed certificate")
    p.add_argument("--log", default="app_health.log")
    args = p.parse_args()

    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
        handlers=[logging.StreamHandler(), logging.FileHandler(args.log)])

    for attempt in range(args.retries):
        up, detail = check(args.url, args.timeout, args.cacert or True)
        if up:
            logging.info("UP   %s - %s", args.url, detail)
            return 0
        if attempt < args.retries - 1:
            time.sleep(2)
    logging.error("DOWN %s - %s", args.url, detail)
    return 1


if __name__ == "__main__":
    sys.exit(main())
