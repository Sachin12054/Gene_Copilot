import subprocess
import time
import os

os.environ["PATH"] = r"C:\Windows\System32;C:\Windows;" + os.environ.get("PATH", "")

chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
user_data = r"C:\Users\sachi\Desktop\Amrita\Sem-7\DNA\Project\scratch\chrome_profile"
desktop_out = r"C:\Users\sachi\Desktop\Amrita\Sem-7\DNA\Project\scratch\desktop_view.png"
mobile_out = r"C:\Users\sachi\Desktop\Amrita\Sem-7\DNA\Project\scratch\mobile_view.png"

url = "http://localhost:3000/analyses/run_699281073b05"

# 1. Desktop 1440x900
cmd_desktop = [
    chrome_path,
    "--headless=new",
    f"--user-data-dir={user_data}",
    "--disable-gpu",
    "--disable-extensions",
    "--virtual-time-budget=6000",
    "--hide-scrollbars",
    "--window-size=1440,1080",
    f"--screenshot={desktop_out}",
    url
]
print("Running desktop screenshot...")
res = subprocess.run(cmd_desktop, capture_output=True, text=True, timeout=30)
print("Desktop exit code:", res.returncode)
print("Desktop file exists:", os.path.exists(desktop_out))
if os.path.exists(desktop_out):
    print("Desktop size:", os.path.getsize(desktop_out))

# 2. Mobile 390x844
cmd_mobile = [
    chrome_path,
    "--headless=new",
    f"--user-data-dir={user_data}_mobile",
    "--disable-gpu",
    "--disable-extensions",
    "--virtual-time-budget=6000",
    "--hide-scrollbars",
    "--window-size=390,844",
    f"--screenshot={mobile_out}",
    url
]
print("Running mobile screenshot...")
res_m = subprocess.run(cmd_mobile, capture_output=True, text=True, timeout=30)
print("Mobile exit code:", res_m.returncode)
print("Mobile file exists:", os.path.exists(mobile_out))
if os.path.exists(mobile_out):
    print("Mobile size:", os.path.getsize(mobile_out))
