import subprocess
import sys
import os


python_exe = sys.executable

script_to_run = "C:/Users/edwin/Informacion/console/console.py"

command = [
    "cmd.exe",
    "/C",
    f'{python_exe} {script_to_run}'
]

print("Launching a new console to run 'console.py'...")

try:
    process = subprocess.Popen(command, creationflags=subprocess.CREATE_NEW_CONSOLE)
    print("Main script continues after launchin new console.")
except Exception as e:
    print(f"Error launching new console: {e}")

