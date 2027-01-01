#!/usr/bin/env python3
"""Check CPU, memory, disk and processes; alert when a threshold is exceeded."""
import argparse
import logging
import os
import sys
import time

import psutil


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cpu", type=float, default=80)
    p.add_argument("--memory", type=float, default=80)
    p.add_argument("--disk", type=float, default=80)
    p.add_argument("--processes", type=int, default=500)
    p.add_argument("--log", default="system_health.log")
    args = p.parse_args()

    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
        handlers=[logging.StreamHandler(), logging.FileHandler(args.log)])

    procs = list(psutil.process_iter(["pid", "name", "status"]))
    for proc in procs:  # first call primes the per-process CPU counter
        try:
            proc.cpu_percent()
        except psutil.Error:
            pass
    time.sleep(1)

    metrics = [
        ("CPU %", psutil.cpu_percent(interval=1), args.cpu),
        ("Memory %", psutil.virtual_memory().percent, args.memory),
        ("Disk % (/)", psutil.disk_usage(os.environ.get("SystemDrive", "C:") + os.sep if sys.platform == "win32" else "/").percent, args.disk),
        ("Process count", len(procs), args.processes),
    ]
    alerts = 0
    for name, value, limit in metrics:
        if value > limit:
            alerts += 1
            logging.warning("ALERT %s = %s (threshold %s)", name, value, limit)
        else:
            logging.info("OK    %s = %s (threshold %s)", name, value, limit)

    usage = []
    for proc in procs:
        try:
            usage.append((proc.cpu_percent(), proc.pid, proc.info["name"]))
        except psutil.Error:
            pass
    for cpu, pid, name in sorted((u for u in usage if u[1] != 0), reverse=True)[:5]:
        logging.info("Top process: pid=%s name=%s cpu=%.1f%%", pid, name, cpu)
    zombies = sum(1 for x in procs if x.info["status"] == psutil.STATUS_ZOMBIE)
    logging.info("Zombie processes: %s", zombies)

    return 1 if alerts else 0


if __name__ == "__main__":
    sys.exit(main())


