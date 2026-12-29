"""Starting, finding and stopping programs."""

import os
import signal
import subprocess
import threading


def start(argv):
    # its own process group, so stopping a service also stops its helpers
    return subprocess.Popen(argv, start_new_session=True, stdin=subprocess.DEVNULL)


def stop(proc, window_closing=False, patience=4):
    """End a program: let it finish by itself if its window is closing, then ask, then insist.

    A browser told to stop doesn't always save new sign-ins first. One whose
    window is closed does, so asking is only for when that hasn't worked.
    """
    def ended():
        try:
            proc.wait(patience)
            return True
        except subprocess.TimeoutExpired:
            return False

    def end():
        if not (window_closing and ended()):
            proc.terminate()
            ended()
        try:
            # whatever is left, helpers included
            os.killpg(proc.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass
    thread = threading.Thread(target=end, daemon=True)
    thread.start()
    return thread


def belongs_to(pid, ancestor):
    """True if pid is ancestor, or was started by it."""
    while pid > 1:
        if pid == ancestor:
            return True
        try:
            with open(f"/proc/{pid}/stat") as f:
                # the program name is in brackets and may contain spaces
                pid = int(f.read().rpartition(")")[2].split()[1])
        except (OSError, ValueError, IndexError):
            return False
    return False


def pause_players(pid):
    """Pause whatever the program with this pid is playing."""
    try:
        names = subprocess.run(["playerctl", "-l"], capture_output=True, text=True, timeout=3).stdout.split()
        for name in names:
            # browsers call themselves something like chromium.instance1234
            number = name.rpartition(".instance")[2].split("_")[0]
            if number.isdigit() and belongs_to(int(number), pid):
                subprocess.run(["playerctl", "-p", name, "pause"], capture_output=True, timeout=3)
    except (OSError, subprocess.TimeoutExpired):
        pass
