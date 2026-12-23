import subprocess
import sys
import pathlib
import shutil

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

    def close(self):
        self.flush()
        self.log_file.close()

def output_check():
    timestamp=subprocess.run(["date", "+%Y_%m_%d_%H_%M_%S"], capture_output=True, check=True, text=True)
    cwd=pathlib.Path.cwd()
    if not pathlib.Path(cwd/'script_output.txt').is_file():
        sys.stdout = DualOutput("script_output.txt")
    else:
        sys.stdout = DualOutput('script_output_'+timestamp.stdout.strip()+'.txt')

def get_hostname():
    try:
        hostname=subprocess.run(
            ["hostname"],
            capture_output=True,
            text=True,
            check=True)
        print("Hostname:", str(hostname.stdout).strip(), sep=" ")
    except (subprocess.CalledProcessError, FileNotFoundError) as error:
        print(f"Failed to get hostname: \n {error}")

def print_time():
    
    try:
        day=subprocess.run(
        ["date", "+%A"],
        capture_output=True,
        text=True,
        check=True)

        date=subprocess.run(
        ["date", "+%B %d %Y"],
        capture_output=True,
        text=True,
        check=True)

        time=subprocess.run(
        ["date", "+%r"],
        capture_output=True,
        text=True,
        check=True)

        timezone=subprocess.run(
        ["date", "+%:z"],
        capture_output=True,
        text=True,
        check=True)

    except (subprocess.CalledProcessError, FileNotFoundError) as error:
        print(f"Failed to get current date and time \n {error}")
        return

    print(str(day.stdout).strip()+ ",", str(date.stdout).strip(), str(time.stdout).strip(), "TimeZone:", str(timezone.stdout).strip(), sep=" ")
    


def print_uptime():

    try:
        uptime=subprocess.run(
        ["uptime", "-p"],
        capture_output=True,
        text=True,
        check=True)

    except (subprocess.CalledProcessError, FileNotFoundError) as error:
        print(f"Failed to get current system uptime \n {error}")
        return

    try:
        with open("/proc/loadavg", "r") as procload:
            system_load_processed=procload.readline().split()
    except OSError as error:
        print(f"Failed to get system load information \n {error}")
        return
    
    print(f"{uptime.stdout.strip()} | Load Average: 1min: {system_load_processed[0]} 5min: {system_load_processed[1]} 15min: {system_load_processed[2]}")
    print()

def print_version():
    print(sys.version)
    print()

def check_disk():
    try:
        df_out=subprocess.run(
            ["df", "-h"],
            capture_output=True,
            text=True,
            check=True)
    except:
        print("Error checking disk infromation using df.")
        print()
        return
    
    disks=df_out.stdout.strip().splitlines()
    NR=(len(disks))

    try:
        print("Low disk available (20%) on the following devices:")
        print("-" * 57)
        for line in range(1,NR):
            percentage=""
            for char in disks[line].split()[4]:
                if char.isdigit():
                    percentage+=char
            if int(percentage) >= 80:
                print("Low disk on: " + disks[line].split()[0], disks[line].split()[2] + " of " + disks[line].split()[1] + " used", sep=" | ")
        print()
    except:
        print("Error occured processing disk information. (The problem is likely with the script!)")

def memory_top():
    try:
        get_high_memory_processes=subprocess.run(
        ["ps","-eo", "uname,pid,%mem,pss,comm", "--sort", "-%mem"],
        capture_output=True,
        text=True,
        check=True
    )
    except subprocess.CalledProcessError as error:
        print (f"Failed to obtain memory usage inforamtion: \n {error}")
        print
        return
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
    try:    
        ps_output=subprocess.run(
            ["ps", "-eo", "uname,pid,%mem,pss,comm", "--sort", "-%mem"],
            capture_output=True,
            text=True,
            check=True
        )
    except (subprocess.CalledProcessError, FileNotFoundError) as error:
        print(f"Failed to obtain memory usage inforamtion: \n {error}")
        print()
        return


    rows=ps_output.stdout.splitlines()
    for nr, r in enumerate(rows[:6]):
        if nr==0:
            header=r.split()
            print(f"{header[0]:<8}{header[1]:>7}{header[2]:>6}{header[3]:>5}  {header[4]:<10}")
            print("-" * 57)
        else:
            columns=r.split()
            columns[3] = str(int(int(columns[3])/1024))
            print(f"{columns[0]:<8}{columns[1]:>7}{columns[2]:>6}{columns[3]:>5}  {columns[4]:<10}")

    print()

def logs():
    log_dir = pathlib.Path('/var/log/')
    journal_dir=log_dir/'journal'
    subs=[x for x in log_dir.rglob("*") if journal_dir not in x.parents]
    files=[f for f in subs if not pathlib.Path(f).is_dir()]
        
    errors_list={}
    failures_list={}
    warnings_list={}
    permerrorcount=0
    
    for file in files:
        try:
            with open(file, "r", encoding="utf-8", errors="replace") as content:
                error_entries=0
                failed_entries=0
                warning_entries=0
                for line in content:
                    line = line.lower()
                    if "error" in line:
                        error_entries+=1
                    if "failed" in line:
                        failed_entries+=1
                    if "warning" in line:
                        warning_entries+=1
                errors_list[file]=error_entries
                failures_list[file]=failed_entries
                warnings_list[file]=warning_entries
        except FileNotFoundError as error:
            print(f"File {file} not found")
            continue        
        except PermissionError:
            if permerrorcount<3:
                print ("Failed to read", file, "Make sure the script is run with sudo privileges", sep=" ")             
            if permerrorcount==3:
                print(".\n.\n.\n"+"Silencing permission errors to avoid spamming the console!")
                print()
            permerrorcount+=1
            continue            

        except Exception as error:
            print(f"An error occured collecting logs data. \n {error}")
            print()
            return
                    
    try:
        sorted_dict = dict(sorted(errors_list.items(), key=lambda item: item[1], reverse=True))
        print("Log files containing Error/Failures/Warnings in /var/log/. (Excluding journal logs!)")
        print("-" * 57)
        for key in sorted_dict:
            if errors_list[key]>0 or failures_list[key]>0 or warnings_list[key]>0:
                print(f"{errors_list[key]:<6} Errors {failures_list[key]:>6} Failures {warnings_list[key]:>6} Warnings {str(key):<}")
        print()
    except Exception as error:
        print(f"Error occured processing sorting logs information. (The problem is likely with the script!) \n {error}")
        print()
        return

def disk_ut():

    try:
        mountpoints=subprocess.run(["findmnt", "--real", "-l", "-n", "-o", "TARGET"], capture_output=True, text=True, check=True)
    except (FileNotFoundError, subprocess.CalledProcessError) as error:
        print(f"Failed to gather mountpoints: {error}")
        return
    if len(mountpoints.stdout.strip())==0:
        print(f"No mountpoints found!")
        return
    print(f"{'Used':>7}   {'Free':>7}   {'Total':>10}   {'Used%':>4}   {'Mountpoint':<}")
    print("-" * 57)
    for mount in mountpoints.stdout.splitlines():
        try:
            diskstat=shutil.disk_usage(mount)
        except OSError as error:
            print(f"Error processing mountpoint {mount}. \n {error}")
            continue
        used_disk=(diskstat.used)/(1024**3)
        free_disk=(diskstat.free)/(1024**3)
        disk_total=(diskstat.total)/(1024**3)
        if disk_total != 0:
            percent_used=f"{diskstat.used/diskstat.total*100:.0f}%"
        else:
            percent_used="ERR"
        print(f"{used_disk:>4.1f} GB   {free_disk:>4.1f} GB   {disk_total:>7.1f} GB    {percent_used:>4}   {mount:<}")
    print()

output=None            
try:
    output_check()
    output=sys.stdout
    get_hostname()
    print_time()
    print_uptime()
    print_version()
    ##check_disk()
    disk_ut()
    ##memory_top()
    topfive()
    logs()

finally:
     if output is not None:
        output = sys.stdout
        sys.stdout = output.terminal
        output.close()
