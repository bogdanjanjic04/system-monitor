#!/usr/bin/env python3
"""System resource monitor that logs CPU, memory, and disk metrics."""

import argparse
import json
import os
import time
from datetime import datetime, timezone


def read_cpu_usage() -> float:
    def read_stat() -> tuple[int, int]:
        with open("/proc/stat", "r") as f:
            line = f.readline()
        fields = [int(x) for x in line.split()[1:]]
        idle = fields[3]
        total = sum(fields)
        return idle, total

    idle1, total1 = read_stat()
    time.sleep(0.1)
    idle2, total2 = read_stat()

    idle_delta = idle2 - idle1
    total_delta = total2 - total1

    if total_delta == 0:
        return 0.0
    return round((1.0 - idle_delta / total_delta) * 100.0, 2)


def read_memory_usage() -> dict[str, int]:
    meminfo: dict[str, int] = {}
    with open("/proc/meminfo", "r") as f:
        for line in f:
            key, value = line.split(":")
            meminfo[key.strip()] = int(value.split()[0])

    total_mb = meminfo["MemTotal"] // 1024
    available_mb = meminfo["MemAvailable"] // 1024
    used_mb = total_mb - available_mb

    return {
        "total_mb": total_mb,
        "available_mb": available_mb,
        "used_mb": used_mb,
        "used_percent": round((used_mb / total_mb) * 100.0, 2),
    }


def read_disk_usage(path: str = "/") -> dict[str, int]:
    if not os.path.exists(path):
        raise FileNotFoundError(f"Path does not exist: {path}")

    stat = os.statvfs(path)
    total_gb = (stat.f_frsize * stat.f_blocks) // (1024 ** 3)
    free_gb = (stat.f_frsize * stat.f_bavail) // (1024 ** 3)
    used_gb = total_gb - free_gb

    return {
        "path": path,
        "total_gb": total_gb,
        "used_gb": used_gb,
        "free_gb": free_gb,
        "used_percent": round((used_gb / total_gb) * 100.0, 2) if total_gb > 0 else 0.0,
    }


def collect_snapshot(disk_path: str) -> dict:
    return {
        "timestamp": datetime.now(timezone.utc).isoformat() + "Z",
        "cpu": {
            "used_percent": read_cpu_usage(),
        },
        "memory": read_memory_usage(),
        "disk": read_disk_usage(disk_path),
    }


def print_snapshot(snapshot: dict) -> None:
    cpu = snapshot["cpu"]["used_percent"]
    mem = snapshot["memory"]
    disk = snapshot["disk"]

    print(f"[{snapshot['timestamp']}]")
    print(f"  CPU:    {cpu}%")
    print(f"  Memory: {mem['used_mb']} MB used / {mem['total_mb']} MB total ({mem['used_percent']}%)")
    print(f"  Disk:   {disk['used_gb']} GB used / {disk['total_gb']} GB total ({disk['used_percent']}%)")
    print()


def write_snapshot(snapshot: dict, output_path: str) -> None:
    with open(output_path, "a") as f:
        f.write(json.dumps(snapshot) + "\n")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Monitor CPU, memory, and disk usage and log to a file."
    )
    parser.add_argument(
        "--interval",
        type=int,
        default=5,
        help="Seconds between each reading (default: 5).",
    )
    parser.add_argument(
        "--output",
        type=str,
        default="metrics.log",
        help="Output log file path (default: metrics.log).",
    )
    parser.add_argument(
        "--disk-path",
        type=str,
        default="/",
        help="Filesystem path to monitor for disk usage (default: /).",
    )
    parser.add_argument(
        "--count",
        type=int,
        default=0,
        help="Number of readings to take. 0 means run until interrupted (default: 0).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    print(f"Monitoring system resources every {args.interval}s. Writing to {args.output}.")
    print("Press Ctrl+C to stop.\n")

    readings = 0
    try:
        while True:
            snapshot = collect_snapshot(args.disk_path)
            print_snapshot(snapshot)
            write_snapshot(snapshot, args.output)

            readings += 1
            if args.count > 0 and readings >= args.count:
                break

            time.sleep(args.interval)
    except KeyboardInterrupt:
        print(f"\nStopped after {readings} reading(s). Log saved to {args.output}.")


if __name__ == "__main__":
    main()
