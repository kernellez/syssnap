#!/usr/bin/env python3
"""
syssnap - take a quick snapshot of a Linux system's health.

The report contains:
  * hostname, current date/time and timezone
  * uptime and load averages
  * Python version
  * disk usage per mountpoint
  * the five processes using the most memory
  * a count of errors, failures and warnings in the files under /var/log/

Everything is printed to the terminal and also saved to a text file in the
current working directory.

Colors are used only when writing to a terminal, and can be turned off by
setting the NO_COLOR environment variable (https://no-color.org). The saved
report is always plain text.

Requirements: Linux, Python 3.6+, and the date, hostname, uptime, findmnt and
ps commands.

Usage:
    python3 syssnap.py
    sudo python3 syssnap.py    # also reads protected log files
"""

import os
import re
import subprocess
import sys
import pathlib
import shutil

# ANSI escape codes
RESET = "\033[0m"
BOLD = "\033[1m"
RED = "\033[31m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
CYAN = "\033[36m"

# Matches any color/style code, used to keep the log file plain
ANSI_PATTERN = re.compile(r"\033\[[0-9;]*m")

# Color only for interactive terminals, and only if NO_COLOR is unset or empty
USE_COLOR = (
    sys.stdout.isatty()
    and not os.environ.get("NO_COLOR")
    and os.environ.get("TERM") != "dumb"
)


def color(text, *styles):
    """Wrap text in the given ANSI styles, if color is enabled."""
    if not USE_COLOR:
        return str(text)
    return "".join(styles) + str(text) + RESET


def usage_color(percent):
    """Pick a color for a disk usage percentage."""
    if percent >= 90:
        return RED      # Critical
    if percent >= 80:
        return YELLOW   # Warning
    return GREEN        # Healthy


class DualOutput:
    """File-like object that writes to both the terminal and a log file."""

    def __init__(self, filename):
        # Keep a reference to the real stdout so it can be restored later
        self.terminal = sys.stdout
        self.log_file = open(filename, "a", encoding="utf-8")

    def write(self, message):
        """Write a message to the terminal and to the log file."""
        self.terminal.write(message)
        self.log_file.write(ANSI_PATTERN.sub("", message))  # No color codes in the file
        self.flush()  # Force immediate writing so logs don't lag

    def flush(self):
        """Flush both output streams."""
        self.terminal.flush()
        self.log_file.flush()

    def close(self):
        """Flush remaining output and close the log file."""
        self.flush()
        self.log_file.close()


def output_check():
    """
    Redirect stdout so the report is also saved to a file.

    The first run creates script_output.txt. If that file already exists,
    a timestamped file is used instead, so earlier reports are kept.
    """
    timestamp = subprocess.run(
        ["date", "+%Y_%m_%d_%H_%M_%S"],
        capture_output=True,
        check=True,
        text=True)

    cwd = pathlib.Path.cwd()

    if not pathlib.Path(cwd / 'script_output.txt').is_file():
        sys.stdout = DualOutput("script_output.txt")
    else:
        sys.stdout = DualOutput('script_output_' + timestamp.stdout.strip() + '.txt')


def get_hostname():
    """Print the system's hostname."""
    try:
        hostname = subprocess.run(
            ["hostname"],
            capture_output=True,
            text=True,
            check=True)
        print(color("Hostname:", BOLD), str(hostname.stdout).strip(), sep=" ")
    except (subprocess.CalledProcessError, FileNotFoundError) as error:
        print(color(f"Failed to get hostname: \n {error}", RED))


def print_time():
    """Print the current weekday, date, time and UTC offset."""
    try:
        # Full weekday name, e.g. "Monday"
        day = subprocess.run(
            ["date", "+%A"],
            capture_output=True,
            text=True,
            check=True)

        # Month, day and year
        date = subprocess.run(
            ["date", "+%B %d %Y"],
            capture_output=True,
            text=True,
            check=True)

        # 12-hour clock time
        time = subprocess.run(
            ["date", "+%r"],
            capture_output=True,
            text=True,
            check=True)

        # Offset from UTC, e.g. "+01:00"
        timezone = subprocess.run(
            ["date", "+%:z"],
            capture_output=True,
            text=True,
            check=True)

    except (subprocess.CalledProcessError, FileNotFoundError) as error:
        print(color(f"Failed to get current date and time \n {error}", RED))
        return

    print(str(day.stdout).strip() + ",", str(date.stdout).strip(), str(time.stdout).strip(), color("TimeZone:", BOLD), str(timezone.stdout).strip(), sep=" ")


def print_uptime():
    """Print how long the system has been running and its load averages."""
    try:
        uptime = subprocess.run(
            ["uptime", "-p"],
            capture_output=True,
            text=True,
            check=True)

    except (subprocess.CalledProcessError, FileNotFoundError) as error:
        print(color(f"Failed to get current system uptime \n {error}", RED))
        return

    # The first three fields are the 1, 5 and 15 minute load averages
    try:
        with open("/proc/loadavg", "r") as procload:
            system_load_processed = procload.readline().split()
    except OSError as error:
        print(color(f"Failed to get system load information \n {error}", RED))
        return

    print(f"{uptime.stdout.strip()} | Load Average: 1min: {system_load_processed[0]} 5min: {system_load_processed[1]} 15min: {system_load_processed[2]}")
    print()


def print_version():
    """Print the version of the Python interpreter running the script."""
    print(sys.version)
    print()


def topfive():
    """
    Print the five processes using the highest percentage of memory.

    PSS (Proportional Set Size) is shown in MB. It splits shared memory
    evenly between the processes that share it.
    """
    try:
        # List all processes, sorted by memory usage (highest first)
        ps_output = subprocess.run(
            ["ps", "-eo", "uname,pid,%mem,pss,comm", "--sort", "-%mem"],
            capture_output=True,
            text=True,
            check=True
        )
    except (subprocess.CalledProcessError, FileNotFoundError) as error:
        print(color(f"Failed to obtain memory usage information: \n {error}", RED))
        print()
        return

    rows = ps_output.stdout.splitlines()

    # Row 0 is the header, rows 1-5 are the top five processes
    for nr, r in enumerate(rows[:6]):
        if nr == 0:
            header = r.split()
            print(color(f"{header[0]:<8}{header[1]:>7}{header[2]:>6}{header[3]:>5}  {header[4]:<10}", BOLD, CYAN))
            print("-" * 57)
        else:
            columns = r.split()
            columns[3] = str(int(int(columns[3]) / 1024))  # Convert KB to MB
            print(f"{columns[0]:<8}{columns[1]:>7}{columns[2]:>6}{columns[3]:>5}  {columns[4]:<10}")

    print()


def logs():
    """
    Count errors, failures and warnings in the files under /var/log/.

    Counts are the number of lines containing "error", "failed" or "warning"
    (case-insensitive). The journal directory is skipped because it holds
    binary files. Results are sorted by error count.
    """
    log_dir = pathlib.Path('/var/log/')
    journal_dir = log_dir / 'journal'

    # Collect every file under /var/log/, except those in the journal directory
    subs = [x for x in log_dir.rglob("*") if journal_dir not in x.parents]
    files = [f for f in subs if not pathlib.Path(f).is_dir()]

    # Per-file counts, keyed by file path
    errors_list = {}
    failures_list = {}
    warnings_list = {}
    permerrorcount = 0

    for file in files:
        try:
            # Undecodable bytes are replaced so binary data doesn't stop the scan
            with open(file, "r", encoding="utf-8", errors="replace") as content:
                error_entries = 0
                failed_entries = 0
                warning_entries = 0
                for line in content:
                    line = line.lower()
                    if "error" in line:
                        error_entries += 1
                    if "failed" in line:
                        failed_entries += 1
                    if "warning" in line:
                        warning_entries += 1
                errors_list[file] = error_entries
                failures_list[file] = failed_entries
                warnings_list[file] = warning_entries
        except FileNotFoundError:
            print(color(f"File {file} not found", YELLOW))
            continue
        except PermissionError:
            # Show only the first three permission errors
            if permerrorcount < 3:
                print(color(f"Failed to read {file} Make sure the script is run with sudo privileges", YELLOW))
            if permerrorcount == 3:
                print(color(".\n.\n.\nSilencing permission errors to avoid spamming the console!", YELLOW))
                print()
            permerrorcount += 1
            continue

        except Exception as error:
            print(color(f"An error occurred collecting logs data. \n {error}", RED))
            print()
            return

    try:
        # Sort files by error count, highest first
        sorted_dict = dict(sorted(errors_list.items(), key=lambda item: item[1], reverse=True))
        print(color("Log files containing Error/Failures/Warnings in /var/log/. (Excluding journal logs!)", BOLD, CYAN))
        print("-" * 57)
        for key in sorted_dict:
            # Only list files with at least one match
            if errors_list[key] > 0 or failures_list[key] > 0 or warnings_list[key] > 0:
                # Pad before coloring so the columns stay aligned
                errors = f"{errors_list[key]:<6} Errors"
                failures = f"{failures_list[key]:>6} Failures"
                warnings = f"{warnings_list[key]:>6} Warnings"
                if errors_list[key]:
                    errors = color(errors, RED)
                if failures_list[key]:
                    failures = color(failures, RED)
                if warnings_list[key]:
                    warnings = color(warnings, YELLOW)
                print(errors, failures, warnings, key)
        print()
    except Exception as error:
        print(color(f"Error occurred while sorting logs information. (The problem is likely with the script!) \n {error}", RED))
        print()
        return


def disk_ut():
    """Print used, free and total space for each real mountpoint."""
    try:
        # --real skips pseudo filesystems such as proc and sysfs
        mountpoints = subprocess.run(
            ["findmnt", "--real", "-l", "-n", "-o", "TARGET"],
            capture_output=True,
            text=True,
            check=True)
    except (FileNotFoundError, subprocess.CalledProcessError) as error:
        print(color(f"Failed to gather mountpoints: {error}", RED))
        return

    if len(mountpoints.stdout.strip()) == 0:
        print(color("No mountpoints found!", YELLOW))
        return

    # Table header
    print(color(f"{'Used':>7}   {'Free':>7}   {'Total':>10}   {'Used%':>4}   {'Mountpoint':<}", BOLD, CYAN))
    print("-" * 57)

    for mount in mountpoints.stdout.splitlines():
        try:
            diskstat = shutil.disk_usage(mount)
        except OSError as error:
            print(color(f"Error processing mountpoint {mount}. \n {error}", RED))
            continue

        # Convert bytes to GB (1024^3)
        used_disk = diskstat.used / (1024**3)
        free_disk = diskstat.free / (1024**3)
        disk_total = diskstat.total / (1024**3)

        # Avoid dividing by zero on empty filesystems
        if disk_total != 0:
            percent = diskstat.used / diskstat.total * 100
            percent_used = color(f"{percent:.0f}%".rjust(4), usage_color(percent))
        else:
            percent_used = color(" ERR", RED)

        print(f"{used_disk:>4.1f} GB   {free_disk:>4.1f} GB   {disk_total:>7.1f} GB    {percent_used}   {mount:<}")
    print()


# --- Main program ---
output = None
try:
    output_check()  # Start copying stdout to a file
    output = sys.stdout

    # Build the report
    get_hostname()
    print_time()
    print_uptime()
    print_version()
    disk_ut()
    topfive()
    logs()

finally:
    # Restore the original stdout and close the file, even if something failed
    if output is not None:
        output = sys.stdout
        sys.stdout = output.terminal
        output.close()