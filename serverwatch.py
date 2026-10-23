import subprocess
import glob
import sys
import re
import pathlib
#release_filepaths = glob.glob("/etc/*release*")
#for file in release_filepaths:
#    with open(file) as f:
#        print(f.read().strip())
#result = subprocess.run(["cat", str(os_release_filepath)])
#print(result)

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

def print_version():
    print(sys.version)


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

# def memory_top():
#     get_high_memory_processes=subprocess.run(
#         ["ps","-eo", "uname,pid,%mem,pss,comm", "--sort", "-%mem"],
#         capture_output=True,
#         text=True,
#         check=True
#     )
#     high_mem_processes=get_high_memory_processes.stdout.splitlines()
#     to_mb=get_high_memory_processes.stdout.splitlines()
#     for li in range (0, 5):
#         for col in range (0,5):
#             if col==3:
#                 if li>0:
#                     cell_text = (str(int(int(to_mb[li].split()[col])*0.001024)) + "MB")
#                     print(f"{cell_text:<7}", end="")
#                     continue                
#             #print(to_mb[li].split()[col], end=" ")
#             cell_text=to_mb[li].split()[col]
#             print(f"{cell_text:<7}", end="")
#         print ()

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

def logs():
#    dir= pathlib.Path('/var/')
    dir = pathlib.Path('/var/log/')
    subs=[x for x in dir.iterdir() if dir.is_dir()]
    files=[f for f in subs if not pathlib.Path(f).is_dir()]
    #print(*files, sep='\n')
    for file in files:
        try:
            with open(file, "r") as content:
#                print("READING FILE", file, sep=" | ")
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
                if error_entries>0 or failed_entries>0 or warning_entries>0:
                    #if error_entries>0:
                    error_found=f"{error_entries} Errors"
                    #if failed_entries>0:
                    failure_found=f"{failed_entries} Failures"
                    #if warning_entries>0:
                    warnings_found=f"{warning_entries} Warnings"
                    print(f"{error_found:>12}, {failure_found:>12}, {warnings_found:>12} {"in"} {file}")
                
        except UnicodeDecodeError:
            next
            
    #print (*subs)        
# get_hostname()
# print_time()
# print_uptime()
# print_version()
# check_disk()
# memory_top()
# topfive()
logs()