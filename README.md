# syssnap

A small Python script that takes a quick health snapshot of a Linux system, prints it in color, and saves a plain-text copy.

## Features

- Hostname, date, time and UTC offset
- Uptime and load averages
- Python version
- Disk usage per mountpoint, color-coded by how full it is
- Top five processes by memory usage
- Error, failure and warning counts for files in `/var/log/` (journal excluded)

## Requirements

- Linux
- Python 3.6 or later (no third-party packages)
- `date`, `hostname`, `uptime`, `findmnt` and `ps`

## Installation

```bash
git clone https://github.com/YOUR-USERNAME/syssnap.git
cd syssnap
```

## Usage

```bash
python3 syssnap.py
```

To include log files that need elevated permissions:

```bash
sudo python3 syssnap.py
```

To turn off colors:

```bash
NO_COLOR=1 python3 syssnap.py
```

Note that `sudo` may not pass `NO_COLOR` through. In that case, use `sudo NO_COLOR=1 python3 syssnap.py`.

## Output

Each run saves a report in the current directory. The first is named `script_output.txt`. Later runs use a timestamped name, such as `script_output_2026_12_23_14_30_00.txt`.

## Disk usage colors

| Usage | Color |
|---|---|
| Below 80% | Green |
| 80% to 89% | Yellow |
| 90% and above | Red |

## Privacy

Reports contain your hostname, mount paths and usernames. Review them before sharing.
