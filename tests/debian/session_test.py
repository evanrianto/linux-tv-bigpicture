"""Drives a launcher session with real key presses and checks what sway shows.

Each scenario gets a session of its own, so run.sh can run them side by side.
"""
import glob
import json
import os
import subprocess
import sys
import time
import urllib.request

def wait_for(check, seconds):
    end = time.time() + seconds
    while time.time() < end:
        try:
            if check():
                return True
        except (OSError, ValueError, IndexError, StopIteration, subprocess.SubprocessError):
            pass
        time.sleep(0.05)
    return False


def expect(what, check, seconds=12):
    start = time.time()
    good = wait_for(check, seconds)
    print(f"{'ok  ' if good else 'FAIL'} {what} ({time.time() - start:.2f}s)", flush=True)
    if not good:
        shot("FAIL")
        print("     on", workspace(), [w[:4] for w in windows()])
        sys.exit(1)


def sway(*args):
    return json.loads(subprocess.run(["swaymsg", "-r", *args], capture_output=True, text=True, check=True).stdout or "null")


def workspace():
    return next(w["name"] for w in sway("-t", "get_workspaces") if w["focused"])


def windows(node=None, place=None):
    node = node or sway("-t", "get_tree")
    if node["type"] == "workspace":
        place = node["name"]
    if node.get("pid"):
        yield place, node["name"], node.get("app_id"), node["fullscreen_mode"], node["pid"]
    for child in node["nodes"] + node["floating_nodes"]:
        yield from windows(child, place)


def key(*names):
    subprocess.run(["wtype", "-s", "150", *[a for n in names for a in ("-k", n, "-s", "60")]], check=True)


def shot(name):
    subprocess.run(["grim", f"/out/{sys.argv[1]}-{name}.png"])


def paused(name):
    return open(f"/tmp/report-{name}").read() == "true"


def services_on(*names):
    return sorted({p for p, *_ in windows() if p.startswith("service-")}) == sorted(f"service-{n}" for n in names)


def frame():
    """A small picture of the screen, as (share that is white, share that is black, raw pixels, width)."""
    raw = subprocess.run(["grim", "-t", "ppm", "-s", "0.1", "-"], capture_output=True, check=True).stdout
    _, size, _, pixels = raw.split(b"\n", 3)
    points = [pixels[i:i + 3] for i in range(0, len(pixels) - 2, 3)]
    white = sum(min(p) > 235 for p in points) / len(points)
    black = sum(max(p) < 8 for p in points) / len(points)
    return white, black, points, int(size.split()[0])


def middle_color():
    _, _, points, width = frame()
    return tuple(points[len(points) // 2 + width // 2 + width // 4])


def film(what, seconds=1.6):
    end, frames, bad = time.time() + seconds, 0, []
    while time.time() < end:
        white, black, _, _ = frame()
        frames += 1
        if white > 0.5 or black > 0.5:
            bad.append((frames, round(white, 2), round(black, 2)))
    print(f"{'FAIL' if bad else 'ok  '} no flash while {what} ({frames} frames) {bad[:5] or ''}", flush=True)
    return bad


def no_flash():
    bad = []
    for what, name in (("opening Alpha", "Return"), ("going Home", "Super_L"), ("returning to Alpha", "Return"),
                       ("going Home again", "Super_L"), ("moving to Beta", "Right"), ("opening Beta", "Return"),
                       ("leaving Beta", "Super_L")):
        press = subprocess.Popen(["wtype", "-s", "150", "-k", name])
        bad += film(what)
        press.wait()
        if what == "opening Beta":
            # on a busy computer it may take longer than the film, and going Home early would cancel it
            expect("Beta was really opened", lambda: workspace() == "service-beta")
    sys.exit(bool(bad))


def launcher():
    return subprocess.run(["pgrep", "-f", "linux_tv daemon --once"], capture_output=True, text=True).stdout.split()[0]


def going_home():
    shot("home")
    key("Return")
    time.sleep(0.25)
    shot("opening")
    expect("Alpha comes to the front", lambda: workspace() == "service-alpha")
    shot("first-moment")
    expect("Alpha plays", lambda: not paused("Alpha"))
    key("Super_L")
    expect("the Windows key returns Home", lambda: workspace() == "home", 2)
    shot("returning")
    expect("Alpha pauses on Home", lambda: paused("Alpha"), 6)
    expect("Alpha stays open", lambda: services_on("alpha"))
    time.sleep(1)
    shot("home-again")
    key("Return")
    expect("Alpha comes straight back", lambda: workspace() == "service-alpha", 3)
    key("XF86HomePage")
    expect("the Home button works too", lambda: workspace() == "home", 2)


def keyboard_lock():
    key("Return")
    expect("Alpha opens", lambda: workspace() == "service-alpha")
    time.sleep(1)
    key("l")
    expect("Alpha locks the keyboard", lambda: any(n == "locked" for _, n, *_ in windows()), 6)
    key("Super_L")
    expect("the Home key beats a keyboard lock", lambda: workspace() == "home", 2)


def switching():
    key("Right", "Return")
    time.sleep(0.4)
    key("Super_L")
    expect("the Home key cancels an opening service", lambda: workspace() == "home", 1)
    time.sleep(3)
    expect("and it closes without coming back", lambda: workspace() == "home" and services_on())
    key("Left", "Return")
    expect("Alpha opens", lambda: workspace() == "service-alpha")
    key("Super_L")
    time.sleep(1)
    key("Right", "Return")
    expect("Beta opens, and Alpha is closed", lambda: workspace() == "service-beta" and services_on("beta"))


def extra_windows():
    key("Return")
    expect("Alpha opens", lambda: workspace() == "service-alpha")
    time.sleep(1)
    key("p")
    expect("a second window from the site is shown", lambda: any(
        n.startswith("Popup") and f and p == "service-alpha" for p, n, _, f, _ in windows()))
    time.sleep(0.5)
    shot("popup")
    expect("and drawn in front", lambda: middle_color() == (0, 100, 0))
    key("w")
    expect("closing it returns to Alpha", lambda: [f for p, _, _, f, _ in windows() if p == "service-alpha"] == [1]
           and workspace() == "service-alpha")
    subprocess.run(["swaymsg", "-q", "kill"])
    expect("closing Alpha returns Home", lambda: workspace() == "home" and services_on())


def background():
    key("Right", "Right", "Return")
    expect("Music opens", lambda: workspace() == "service-music")
    expect("Music plays", lambda: not paused("Music"))
    key("Super_L")
    time.sleep(3)
    expect("Music keeps playing on Home", lambda: workspace() == "home" and not paused("Music"))
    shot("music-open")
    key("Down", "Return")
    expect("a native program opens beside Music", lambda: workspace() == "service-native" and services_on("music", "native"))
    key("Super_L")
    expect("Home from the native program", lambda: workspace() == "home", 2)
    time.sleep(1)
    key("Left", "Return")
    time.sleep(2)
    expect("a broken service leaves Home on screen", lambda: workspace() == "home")
    shot("broken")


def crashes():
    home = next(pid for p, *_, pid in windows() if p == "home")
    os.kill(home, 9)
    expect("Home comes back after a crash", lambda: any(p == "home" and pid != home and f for p, _, _, f, pid in windows()))
    old = launcher()
    os.kill(int(old), 9)
    expect("the launcher comes back after a crash", lambda: launcher() != old)
    time.sleep(3)
    expect("with a single Home and nothing else open", lambda: [p for p, *_ in windows()] == ["home"] and workspace() == "home")
    time.sleep(1)
    key("Return")
    expect("and services still open", lambda: workspace() == "service-alpha")


def sign_in():
    key("Return")
    expect("Alpha opens", lambda: workspace() == "service-alpha")
    time.sleep(1)
    key("s")
    expect("signing in to Alpha", lambda: any(n == "signed in" for _, n, *_ in windows()))
    key("Super_L")
    time.sleep(0.5)
    key("Right", "Return")
    expect("Alpha closes by itself, without being forced", lambda: not any(p == "service-alpha" for p, *_ in windows()), 4)
    expect("Beta opens", lambda: workspace() == "service-beta")
    key("Super_L")
    time.sleep(0.5)
    key("Left", "Return")
    expect("Alpha is still signed in", lambda: any(n == "Alpha remembers me" for _, n, *_ in windows()))


def reopening():
    key("Return")
    expect("Alpha opens", lambda: workspace() == "service-alpha")
    time.sleep(1)
    key("Super_L")
    time.sleep(0.6)
    key("Delete", "Return")
    expect("Alpha opens again right after being closed", lambda: workspace() == "service-alpha", 8)
    time.sleep(2)
    expect("and stays open", lambda: workspace() == "service-alpha" and services_on("alpha"), 1)
    key("Super_L")
    time.sleep(0.6)
    key("Delete", "Right", "Return", "Super_L", "Return")
    expect("Beta opens after being cancelled", lambda: workspace() == "service-beta", 8)
    time.sleep(2)
    expect("and stays open too", lambda: workspace() == "service-beta" and services_on("beta"), 1)


def settings():
    path = os.path.expanduser("~/.config/linux-tv/settings.toml")
    key("Return")
    expect("Alpha opens", lambda: workspace() == "service-alpha")
    open(path, "w").write("text_size = 'big'")
    key("Super_L")
    time.sleep(1)
    shot("mistake")
    key("Return")
    expect("the old settings still work", lambda: workspace() == "service-alpha")
    subprocess.run(["cp", "/app/src/linux_tv/default.toml", path], check=True)
    key("Super_L")
    time.sleep(1)
    subprocess.run(["swaymsg", "-q", "output HEADLESS-1 mode --custom 3840x2160"], check=True)
    if os.environ["RELEASE"] != "bookworm":  # its sway doesn't report screen changes
        expect("a 4K screen is scaled", lambda: sway("-t", "get_outputs")[0]["scale"] == 2.0)
    time.sleep(1)
    shot("all-services")


def leaving():
    key("Return")
    expect("Alpha opens", lambda: workspace() == "service-alpha")
    key("Super_L")
    time.sleep(1)
    key("Down", "Down", "Return")
    expect("Sleep suspends the machine", lambda: "suspend" in open("/tmp/systemctl").read(), 4)
    shot("strip")
    key("Right", "Return")
    if not wait_for(lambda: subprocess.run(["pgrep", "-x", "sway"], capture_output=True).returncode, 12):
        sys.exit("FAIL Exit to desktop ends the session")
    if not wait_for(lambda: subprocess.run(["pgrep", "-f", "user-data-dir"], capture_output=True).returncode, 8):
        sys.exit("FAIL something is still running")
    print("ok   Exit to desktop ends the session and leaves nothing running")


if not wait_for(lambda: urllib.request.urlopen("http://127.0.0.1:8000/favicon.ico"), 10):
    sys.exit("the stand-in sites didn't start")
if not wait_for(lambda: glob.glob("/run/user/1000/sway-ipc*"), 15):
    sys.exit("sway didn't start:\n" + open("/tmp/session.log").read())
os.environ["SWAYSOCK"] = glob.glob("/run/user/1000/sway-ipc*")[0]
os.environ["WAYLAND_DISPLAY"] = "wayland-1"

expect("Home opens full screen", lambda: any(p == "home" and f and n == "Home" for p, n, _, f, _ in windows()), 20)
expect("Home is on screen", lambda: workspace() == "home")
time.sleep(1.5)
globals()[sys.argv[1]]()
