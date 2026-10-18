import subprocess
import glob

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
    print("today is: "+str(day.stdout).strip()+",", str(date.stdout).strip(), sep=" ")


get_hostname()
print_time()