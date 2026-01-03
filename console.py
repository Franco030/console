import time
import datetime
import curses
import shutil
import subprocess
import sys
import os

current_dir = os.getcwd()
parent_dir = os.path.dirname(current_dir)

def do_hello():
    """
    This function prints a greeting message.
    """

    print("Hello! How can I assist you today?")

def do_exit():
    """
    This function exits the console.
    """

    print("Exiting the console. Goodbye!")
    sys.exit(0)

def do_echo(*args):
    """
    Handles the echo command.
    Prints the provided text back to the console.
    Arguments are passed as a tuple.
    Usage: echo <text>
    """
    text_to_echo = " ".join(args)
    if text_to_echo:
        print(text_to_echo)
    else:
        print("Usage: echo <text>")

def do_list():
    """
    This function lists the files in the current directory.
    """

    try:
        files = os.listdir(current_dir)
        for file in files:
            print(f"- {file}")
    except Exception as e:
        print(f"Error listing files: {e}")

def do_cd(*args):
    """
    Changes the current working directory.
    Usage: cd <directory>
    If no directory is specified, it prints the current directory.
    """
    global current_dir

    if not args:
        print(f"Current directory: {current_dir}")
        return

    new_dir = args[0]
    try:
        os.chdir(new_dir)
        current_dir = os.getcwd()
        print(f"Changed directory to: {current_dir}")
    except Exception as e:
        print(f"Error changing directory: {e}")

def do_open(*args):
    """
    Opens a text file in a simple full-screen CLI editor.
    Usage: open <filename>
    Supports arrow keys and basic editing.
    Save with Ctrl+S and exit with Ctrl+Q.
    """
    if not args:
        print("Usage: open <filename>")
        return

    filename = args[0]

    if not os.path.isfile(filename):
        print(f"File not found: {filename}")
        return

    def editor(stdscr):
        curses.curs_set(1)
        stdscr.clear()
        stdscr.keypad(True)

        try:
            with open(filename, "r") as f:
                lines = f.read().splitlines()
        except Exception as e:
            lines = [f"Error reading file: {e}"]

        if not lines:
            lines = [""]

        y, x = 0, 0
        while True:
            stdscr.clear()
            height, width = stdscr.getmaxyx()

            for idx, line in enumerate(lines[:height - 1]):
                stdscr.addstr(idx, 0, line[:width - 1])

            stdscr.move(y, x)
            stdscr.refresh()

            key = stdscr.getch()

            if key == curses.KEY_UP and y > 0:
                y -= 1
                x = min(x, len(lines[y]))
            elif key == curses.KEY_DOWN and y < len(lines) - 1:
                y += 1
                x = min(x, len(lines[y]))
            elif key == curses.KEY_LEFT and x > 0:
                x -= 1
            elif key == curses.KEY_RIGHT and x < len(lines[y]):
                x += 1
            elif key in (curses.KEY_BACKSPACE, 127, 8):
                if x > 0:
                    lines[y] = lines[y][:x - 1] + lines[y][x:]
                    x -= 1
                elif y > 0:
                    prev_len = len(lines[y - 1])
                    lines[y - 1] += lines[y]
                    del lines[y]
                    y -= 1
                    x = prev_len
            elif key == 10:  # Enter key
                lines.insert(y + 1, lines[y][x:])
                lines[y] = lines[y][:x]
                y += 1
                x = 0
            elif key == 19:
                try:
                    with open(filename, "w") as f:
                        f.write("\n".join(lines))
                    stdscr.addstr(height - 1, 0, "[Saved] Press any key to continue...")
                except Exception as e:
                    stdscr.addstr(height - 1, 0, f"[Error saving: {e}]")
                stdscr.refresh()
                stdscr.getch()
            elif key == 17:
                break
            elif key == 9:
                tab_spaces = "    "
                lines[y] = lines[y][:x] + tab_spaces + lines[y][x:]
                x += len(tab_spaces)
            elif 32 <= key <= 126:
                lines[y] = lines[y][:x] + chr(key) + lines[y][x:]
                x += 1

    curses.wrapper(editor)

def do_exec(*args):
    """
    Executes a python script in a new console.
    Usage: exec <file>
    """
    if not args:
        print("Usage: exec <file>")
        return

    exec_mode = args[0]
    eg_file = args[:1][0]
    if not os.path.isfile(eg_file):
        print(f"File not found: {eg_file}")
        return
    
    eg_file = os.path.abspath(eg_file)

    if (exec_mode == "python"):
        python_exe = shutil.which("python") or shutil.which("python3")
        command = [
            "cmd.exe",
            "/K",
            f'{python_exe} {eg_file}'
        ]
    # elif (exec_mode == "video"):
    #     video_exe = shutil.which("")
        
    try:
        process = subprocess.Popen(command, creationflags=subprocess.CREATE_NEW_CONSOLE)
        print(f"Executing '{eg_file}' in a new console...")
        process.wait(timeout=3)
    except Exception as e:
        return
    
def do_read(*args):
    """
    Reads a file and prints its content to the console.
    Usage: read <filename>
    """
    if not args:
        print("Usage: read <filename>")
        return

    filename = args[0]

    if not os.path.isfile(filename):
        print(f"File not found: {filename}")
        return

    try:
        with open(filename, "r") as f:
            content = f.read()
            print(content)
    except Exception as e:
        print(f"Error reading file '{filename}': {e}")

    
def do_mkdir(*args):
    """
    Creates a new directory.
    Usage: mkdir <directory_name>
    """
    if not args:
        print("Usage: mkdir <directory_name>")
        return

    dir_name = args[0]
    try:
        os.makedirs(dir_name, exist_ok=True)
        print(f"Directory '{dir_name}' created successfully.")
    except Exception as e:
        print(f"Error creating directory: {e}")

def do_rmdir(*args):
    """
    Removes a directory.
    Usage: rmdir <directory_name>
    """
    if not args:
        print("Usage: rmdir <directory_name>")
        return

    dir_name = args[0]
    try:
        os.rmdir(dir_name)
        print(f"Directory '{dir_name}' removed successfully.")
    except Exception as e:
        print(f"Error removing directory: {e}")

def do_tree(root_path = None, prefix=""):
    """
    Recursively prints a folder tree starting at rootpath.
    Usage: tree
    """

    if root_path is None:
        root_path = current_dir

    entries = sorted(os.listdir(root_path))
    entries_count = len(entries)

    for index, entry in enumerate(entries):
        path = os.path.join(root_path, entry)
        connector = "└──" if index == entries_count - 1 else "├──"

        print(prefix + connector + entry)

        if os.path.isdir(path):
            extension = "   " if index == entries_count - 1 else "│   "
            do_tree(root_path=path, prefix = prefix + extension)

def do_rmtree(*args):
    """
    Removes a directory and all its contents.
    Usage: rmtree <directory_name>
    """
    if not args:
        print("Usage: rmtree <directory_name>")
        return

    dir_name = args[0]

    if not os.path.isdir(dir_name):
        print(f"Directory not found: {dir_name}")
        return
    
    try:
        shutil.rmtree(dir_name)
        print(f"Directory '{dir_name}' and all its contents removed successfully.")
    except Exception as e:
        print(f"Error removing directory: {e}")

def do_mkfile(*args):
    """
    Creates a new file.
    Usage: mkfile <filename>
    """
    if not args:
        print("Usage: mkfile <filename>")
        return

    filename = args[0]
    try:
        with open(filename, "w") as f:
            f.write("")
        print(f"File '{filename}' created successfully.")
    except Exception as e:
        print(f"Error creating file: {e}")

def do_rmfile(*args):
    """
    Removes a file.
    Usage: rmfile <filename>
    """
    if not args:
        print("Usage: rmfile <filename>")
        return

    filename = args[0]
    try:
        os.remove(filename)
        print(f"File '{filename}' removed successfully.")
    except Exception as e:
        print(f"Error removing file: {e}")

def do_cp(*args):
    """
    Copies a file or a directory from source to destination.
    Usage: cp <source> <destination>
    - if source is a file, it's copied
    - if source is a directory, it's copied recursively
    """

    if len(args[0]) < 2:
        print("Usage: cp <source> <destination>")
        return
    
    parts = args[0].split(maxsplit=1)
    source = parts[0].lower()
    destination = parts[1:][0]

    if not os.path.exists(source):
        print(f"Source '{source}' does not exist.")
        return
    
    try:
        if os.path.isfile(source):
            shutil.copy2(source, destination)
        elif os.path.isdir(source):
            if os.path.exists(destination):
                destination = os.path.join(destination, os.path.basename(source))
            shutil.copytree(source, destination, dirs_exist_ok=True)
        else:
            print(f"Unsupported source type: {source}")
            return
        print(f"Copied '{source}' to '{destination}' successfully.")
    except Exception as e:
        print(f"Error copying '{source}' to '{destination}': {e}")


def do_mv(*args):
    """
    Moves a file or a directory from source to destination.
    Usage: mv <source> <destination>
    - if source is a file, it's moved
    - if source is a directory, it's moved recursively
    """
    global parent_dir

    if len(args[0]) < 2:
        print("Usage: mv <source> <destination>")
        return
    
    parts = args[0].split(maxsplit=1)
    source = parts[0].lower()
    destination = parts[1:][0] + "/" + source

    if (parts[1:][0] == os.path.basename(parent_dir).lower()):
        print("you made it")

    if not os.path.exists(source):
        print(f"Source '{source}' does not exist.")
        return
    
    try:
        if (parts[1:][0] == os.path.basename(parent_dir).lower()):
            shutil.move(source, parent_dir + "/" + source)
            print(f"Moved '{source}' to '{parent_dir}' successfully.")
        else:
            shutil.move(source, destination)
            print(f"Moved '{source}' to '{destination}' successfully.")
    except Exception as e:
        print(f"Error moving '{source}' to '{destination}': {e}")

def do_sleep(*args):
    """
    Sleeps for a specified number of seconds.
    Usage: sleep <seconds>
    """

    if not args:
        print("Usage: sleep <seconds>")
        return
    
    try:
        seconds = int(args[0])
        if seconds < 0:
            raise ValueError("Negative sleep time is not allowed.")
        print(f"Sleeping for {seconds} seconds...")
        time.sleep(seconds)
        print("Awake now!")
    except ValueError as e:
        print(f"Invalid input: {e}")

def do_date():
    """
    Prints the date
    Usage: date
    """

    print(datetime.datetime.now().strftime("%d-%m-%Y %H:%M:%S"))

def do_whoami():
    """
    Prints the current logged user
    Usage: whoami
    """

    print(os.getlogin())


def do_help(command_dict, *args):
    """
    This function prints the available commands.
    Usage: help [command_name]
    If a command name is provided, it prints the help for that command.
    """

    if not args:
        print(f"{'Available commands:':-^6}")

        for command_name in command_dict:
            print(f"- {command_name}")
        print("-" * 30)
    else:
        target_command = args[0].lower()
        if target_command in command_dict:
            print(command_dict[target_command].__doc__)
        else:
            print("Unknown command. Type 'help' for available commands.")


def run_console():
    """
    This function implements a simple console-like interface.
    It continously prompts the user for input.
    """

    print(f"{'Welcome to the console!':-^10}")
    print("Type 'help' for available commands, or 'exit' to quit")
    print("-" * 30)

    commands = {
        "hello": do_hello,
        "help": lambda *args: do_help(commands, *args),
        "exit": do_exit,
        "echo": do_echo,
        "list": do_list,
        "cd": do_cd,
        "open": do_open,
        "exec": do_exec,
        "read": do_read,
        "mkdir": do_mkdir,
        "rmdir": do_rmdir,
        "rmtree": do_rmtree,
        "mkfile": do_mkfile,
        "rmfile": do_rmfile,
        "cp": do_cp,
        "mv": do_mv,
        "sleep": do_sleep,
        "date": do_date,
        "whoami": do_whoami,
        "tree": do_tree
    }

    while True:
        command_line = input(f"{current_dir} personal console>").strip().lower()
        global parent_dir
        parent_dir = os.path.dirname(current_dir)

        if not command_line:
            continue

        parts = command_line.split(maxsplit=1)
        command_name = parts[0].lower()
        args_list = parts[1:]

        if command_name in commands:
            action_function = commands[command_name]
            action_function(*args_list)
        else:
            print(f"Unknown command: '{command_name}'")

run_console()