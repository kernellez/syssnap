import subprocess
import glob
import sys
import re
import pathlib
import os

#release_filepaths = glob.glob("/etc/*release*")
#for file in release_filepaths:
#    with open(file) as f:
#        print(f.read().strip())
#result = subprocess.run(["cat", str(os_release_filepath)])
#print(result)

class DualOutput:
    def __init__(self, filename):
        self.terminal = sys.stdout
        self.log_file = open(filename, "a", encoding="utf-8")

    def write(self, message):
        self.terminal.write(message)
        self.log_file.write(message)
        self.flush() # Force immediate writing so logs don't lag

    def flush(self):
        self.terminal.flush()
        self.log_file.flush()

def output_check():
    timestamp=subprocess.run(["date", "+%Y_%m_%d_%H_%M_%S"], capture_output=True, check=True, text=True)
    cwd=pathlib.Path(os.getcwd())
    for file in cwd.iterdir():
        if file.is_dir() != 1:
            if file.name=="script_output.txt":
                sys.stdout = DualOutput('script_output_'+timestamp.stdout.strip())
            else:
                sys.stdout = DualOutput("script_output.txt")

def get_hostname():
    global hostname
    hostname=subprocess.run(
        ["hostname"],
        capture_output=True,
        text=True,
        check=True)
    print(str(hostname.stdout).strip())

def print_time():
    day=subprocess.run(
        ["date", "+%A"],
        capture_output=True,
        text=True,
        check=True)

    date=subprocess.run(
        ["date", "+%B %d %Y"],
        capture_output=True,
        text=True,
        check=True
    )

    time=subprocess.run(
        ["date", "+%r"],
        capture_output=True,
        text=True,
        check=True
    )

    timezone=subprocess.run(
        ["date", "+%:z"],
        capture_output=True,
        text=True,
        check=True
    )

    print(str(day.stdout).strip()+ ",", str(date.stdout).strip(), str(time.stdout).strip(), "TimeZone:", str(timezone.stdout).strip(), sep=" ")
    


def print_uptime():
    uptime=subprocess.run(
        ["uptime", "-p"],
        capture_output=True,
        text=True,
        check=True
    )

    system_load=subprocess.run(
        ["uptime"],
        capture_output=True,
        text=True,
        check=True,
    )
    system_load_processed=system_load.stdout.strip().split()
    print("Load Average: " + "1 min: " + system_load_processed[7], "5 min: " + system_load_processed[8], "15 min: " + (system_load_processed[9]), sep=" ")
    print()

def print_version():
    print(sys.version)
    print()

def check_disk():
    df_out=subprocess.run(
        ["df", "-h"],
        capture_output=True,
        text=True,
        check=True
    )
    disks=df_out.stdout.strip().splitlines()
    NR=(len(disks))
    for line in range(1,NR):
        percentage=""
        for char in disks[line].split()[4]:
            if char.isdigit():
                percentage+=char
        if int(percentage) >= 80:
            print("Low disk on: " + disks[line].split()[0], disks[line].split()[2] + " of " + disks[line].split()[1] + " used", sep=" | ")
    print()

def memory_top():
    get_high_memory_processes=subprocess.run(
        ["ps","-eo", "uname,pid,%mem,pss,comm", "--sort", "-%mem"],
        capture_output=True,
        text=True,
        check=True
    )
    high_mem_processes=get_high_memory_processes.stdout.splitlines()
    to_mb=get_high_memory_processes.stdout.splitlines()
    for li in range (0, 5):
        for col in range (0,5):
            if col==3:
                if li>0:
                    cell_text = (str(int(int(to_mb[li].split()[col])*0.001024)) + "MB")
                    print(f"{cell_text:<7}", end="")
                    continue                
            #print(to_mb[li].split()[col], end=" ")
            cell_text=to_mb[li].split()[col]
            print(f"{cell_text:<7}", end="")
        print ()

def topfive():
    ps_output=subprocess.run(
        ["ps", "-eo", "uname,pid,%mem,pss,comm", "--sort", "-%mem"],
        capture_output=True,
        text=True,
        check=True
    )
    rows=ps_output.stdout.splitlines()
    for nr, r in enumerate(rows[:6]):
        if nr==0:
            header=r.split()
            print(f"{header[0]:<8}{header[1]:>7}{header[2]:>6}{header[3]:>5}  {header[4]:<10}")
            print("-" * 50)
        else:
            columns=r.split()
            columns[3] = str(int(int(columns[3])/1024))
            print(f"{columns[0]:<8}{columns[1]:>7}{columns[2]:>6}{columns[3]:>5}  {columns[4]:<10}")
    print()

def logs():
    dir = pathlib.Path('/var/log/')
    subs=[x for x in dir.rglob("*")]
    files=[f for f in subs if not pathlib.Path(f).is_dir()]
    errors_list={}
    failures_list={}
    warnings_list={}
    for file in files:
        try:
            with open(file, "r") as content:
                line=content.readlines()
                error_entries=0
                failed_entries=0
                warning_entries=0
                for li in line:
                    if li.find("error") != -1:
                        error_entries+=1
                    if li.find("failed") != -1:
                        failed_entries=+1
                    if li.find("warning") != -1:
                        warning_entries=+1
                errors_list[file]=error_entries
                failures_list[file]=failed_entries
                warnings_list[file]=warning_entries
        except UnicodeDecodeError:
            next
    sorted_dict = dict(sorted(errors_list.items(), key=lambda item: item[1], reverse=True))
    print("Log files containing Error/Failures/Warnings in /var/log/")
    print("-" * 57)
    for key in sorted_dict:
        if errors_list[key]>0 or failures_list[key]>0 or warnings_list[key]>0:
            print(f"{errors_list[key]:<6} Errors {failures_list[key]:>6} Failures {warnings_list[key]:>6} Warnings {str(key):<}")
    print()


# def save():
#     with open('/home/dave/shitt.txt', "w") as fi:
#         #fi.write()
#         print(get_hostname(), file=fi)
 
output_check()
get_hostname()
print_time()
print_uptime()
print_version()
check_disk()
#memory_top()
topfive()
logs()
#save()