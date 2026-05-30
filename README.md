# system-monitor

A command-line tool that reads CPU, memory, and disk usage directly from the Linux kernel and logs each reading to a file.

It reads from `/proc/stat` and `/proc/meminfo` instead of relying on external libraries. Each reading is stored as a JSON line in the output file.

## Requirements

- Python 3.10+
- Linux (reads from `/proc` and uses `os.statvfs`)

## Usage

```
python monitor.py [--interval N] [--output FILE] [--disk-path PATH] [--count N]
```

### Arguments

| Argument | Default | Description |
|---|---|---|
| `--interval` | `5` | Seconds between each reading |
| `--output` | `metrics.log` | Path to the log file |
| `--disk-path` | `/` | Filesystem path to check for disk usage |
| `--count` | `0` | Number of readings. `0` runs until you press Ctrl+C |

### Examples

Run indefinitely, reading every 10 seconds:
```
python monitor.py --interval 10
```

Take 20 readings and stop:
```
python monitor.py --count 20 --output session.log
```

Monitor a specific mount point:
```
python monitor.py --disk-path /home
```

## Output format

Each reading is one JSON line in the log file:

```json
{
  "timestamp": "2026-05-26T14:00:00Z",
  "cpu": { "used_percent": 12.4 },
  "memory": { "total_mb": 16000, "available_mb": 9200, "used_mb": 6800, "used_percent": 42.5 },
  "disk": { "path": "/", "total_gb": 512, "used_gb": 120, "free_gb": 392, "used_percent": 23.4 }
}
```

The log file grows one line per reading. You can parse it with any JSON-lines reader or with a simple Python script.

## Why this exists

This project is a minimal implementation of what observability tools like Prometheus node_exporter do at the lowest level: collect system metrics on a schedule and store them for later analysis.
