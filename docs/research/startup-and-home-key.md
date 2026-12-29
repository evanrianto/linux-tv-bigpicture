# Startup, switching and the Home key on Debian

Researched 2026-12-29 from documentation and source code. Nothing here was run on real hardware.

Labels: **[Doc]** = stated in project docs, package data or source code. **[User]** = user report. **[Inference]** = our conclusion, not tested. **[Unverified]** = could not be confirmed.

## Summary

- **Best fit: a dedicated Wayland session running labwc, with sway as the alternative.** Both are in Debian stable, need no desktop shell, keep the launcher open underneath the browser, and can bind one key to "go Home". [Inference from the facts below]
- **A web page can swallow the key on some systems.** Chromium's Keyboard Lock asks a Wayland compositor to ignore *all* its shortcuts. KDE obeys, and GNOME obeys after a prompt. Sway obeys unless the binding is marked `--inhibited`. labwc does not implement that request.
- **Keep the normal desktop as a separate login session.** Autologin picks the launcher session. Leaving it returns to the login screen, where the desktop can be chosen.
- **cage** is the simplest kiosk but has no configurable keys. **gamescope** is aimed at games, and is not in stable's main archive. **GNOME Kiosk** has no simple custom-key setting. **Full KDE or GNOME** works, but can show the desktop and needs extra care for the key.
- **NVIDIA is the main hardware risk.** Debian's packaged driver is still the 550 series, even in testing. Intel and AMD use the ordinary Mesa stack.

## Comparison

"Survives lock" means the Home key still works if a page has locked the keyboard.

| Option | Stable (13 trixie) | Testing (14 forky) | Start without a desktop | Return to Home without a flash | Home key | Survives lock |
|---|---|---|---|---|---|---|
| **labwc** (Wayland) | 0.8.3 | 0.20.3 | Yes | Yes: raise the launcher window | Built in | Yes: lock request not implemented |
| **sway** (Wayland) | 1.10.1 | 1.12 | Yes | Yes: switch workspace | Built in | Yes, with `bindsym --inhibited` |
| **cage** (Wayland) | 0.2.0 | 0.3.1 | Yes | Close the browser; 0.3.1 can also raise a window | None; needs an input daemon | Yes, through the daemon |
| **gamescope** (Wayland) | Backports only, 3.16.22 | 3.16.24 (contrib) | Yes | Possible; poorly documented outside Steam | No user setting found | Unverified |
| **GNOME Kiosk** (Wayland) | 48.0 | 51.0 | Yes | Likely; no documented window switcher | No simple setting; use a daemon | Yes, through the daemon |
| **KDE Plasma** (Wayland) | 6.3.6 | 6.7.4 | No, unless the shell is replaced | Yes, with animations off | Built in | **No**; needs a daemon |
| **Plasma Bigscreen** | Not packaged | 6.7.4 | Yes; it is its own TV home screen | Yes, to *its* home | KWin's | **No**; same compositor |
| **GNOME Shell** (Wayland) | 48.7 | 51.0 | No | Yes, but shell UI can appear | Built in | Only if the lock prompt is denied |
| **X11 + openbox** | 3.6.1 | 3.6.1 | Yes | Yes: raise the window | Global key grab | Usually; see below |

The flash and "start without a desktop" columns are [Inference] from each design. Versions are from the [Debian archive query](https://api.ftp-master.debian.org/madison?package=cage+labwc+sway+gamescope+gnome-kiosk+kwin-wayland+plasma-bigscreen+gnome-shell+openbox&s=stable,stable-backports,testing). [Doc]

Release context: Debian 13 "trixie" is stable and "forky" is testing ([releases](https://www.debian.org/releases/)). Forky's freeze starts 2027-03-15, with the hard freeze on 2027-05-15 ([release team](https://release.debian.org/)), so testing versions may still move. [Doc]

## Can a page swallow the key?

### What the browser does

- The Wayland shortcut-inhibit protocol lets a window ask to receive every key, including compositor shortcuts. The compositor is "under no obligation" to give up all of them ([protocol](https://gitlab.freedesktop.org/wayland/wayland-protocols/-/blob/main/unstable/keyboard-shortcuts-inhibit/keyboard-shortcuts-inhibit-unstable-v1.xml)). [Doc]
- Chromium 156, the version in stable, sends that request when a page uses Keyboard Lock in fullscreen. It cannot limit it to certain keys, so the request covers everything. The one exception is a page that locks only Escape, for which nothing is sent ([source](https://chromium.googlesource.com/chromium/src/+/refs/tags/156.0.8078.79/ui/ozone/platform/wayland/host/wayland_keyboard.cc)). [Doc]
- Plain fullscreen, without Keyboard Lock, does not trigger it according to the same code. [Doc]
- An older report says Chromium's `--app` windows blocked KDE's global shortcuts even without a lock ([KDE bug 457258](https://bugs.kde.org/show_bug.cgi?id=457258), 2022). [User] In version 156 the request is only created through the Keyboard Lock path, so this looks fixed. [Inference] Retest it, because `--app` and kiosk windows are what a launcher would use.
- Firefox does not support `navigator.keyboard.lock()` ([MDN data](https://github.com/mdn/browser-compat-data/blob/main/api/Keyboard.json)). Its development source has a separate fullscreen `keyboardLock` option, on by default on desktop ([prefs](https://github.com/mozilla-firefox/firefox/blob/main/modules/libpref/init/StaticPrefList.yaml)). It passes Firefox's own reserved shortcuts to the page ([source](https://github.com/mozilla-firefox/firefox/blob/main/dom/events/GlobalKeyListener.cpp)). [Doc] Whether it also asks the compositor, and which release has it, is [Unverified].
- Whether Netflix, Disney+ or the others use Keyboard Lock at all is [Unverified].

### What each compositor does

- **labwc:** no reference to the protocol in the [0.8.3](https://github.com/labwc/labwc/tree/0.8.3) or [0.20.3](https://github.com/labwc/labwc/tree/0.20.3) source. Its keys are only suspended by its own `ToggleKeybinds` action ([actions](https://github.com/labwc/labwc/blob/0.8.3/docs/labwc-actions.5.scd)), which we would not bind. The later `overrideInhibition` option is a further safeguard, absent from 0.8.3 ([config](https://github.com/labwc/labwc/blob/0.20.3/docs/labwc-config.5.scd)). [Doc] A future version could add the protocol, so set that option once available. [Inference]
- **sway:** inhibitors are honoured by default. A binding with `--inhibited` still fires, and `seat * shortcuts_inhibitor disable` turns the feature off ([sway(5)](https://github.com/swaywm/sway/blob/1.10.1/sway/sway.5.scd), [sway-input(5)](https://github.com/swaywm/sway/blob/master/sway/sway-input.5.scd)). [Doc]
- **KDE:** KWin skips global shortcuts while an inhibitor is active, in both [6.3](https://invent.kde.org/plasma/kwin/-/blob/Plasma/6.3/src/input.cpp) and [6.7](https://invent.kde.org/plasma/kwin/-/blob/Plasma/6.7/src/input.cpp). We found no exemption for a chosen shortcut in that code. [Doc]
- **GNOME Shell:** asks the user to allow or deny, and remembers the answer for recognised apps ([source](https://gitlab.gnome.org/GNOME/gnome-shell/-/blob/gnome-48/js/ui/inhibitShortcutsDialog.js)). If allowed, only "restore shortcuts" and the virtual-terminal keys are exempt ([mutter](https://gitlab.gnome.org/GNOME/mutter/-/blob/gnome-48/src/core/keybindings.c)). [Doc]
- **GNOME Kiosk:** disables the "restore shortcuts" key and supplies no prompt ([source](https://gitlab.gnome.org/GNOME/gnome-kiosk/-/blob/48.0/compositor/kiosk-compositor.c)). [Doc] What happens to a lock request there is [Unverified].
- **X11:** a key grab on the root window takes priority over the same grab on a child window, but fails while another program holds the whole keyboard ([XGrabKey](https://www.x.org/releases/current/doc/man/man3/XGrabKey.3.xhtml)). Chromium's lock grabs individual keys on its own window and deliberately avoids grabbing the whole keyboard ([source](https://chromium.googlesource.com/chromium/src/+/refs/tags/156.0.8078.79/ui/ozone/platform/x11/x11_keyboard_hook.cc)). [Doc] So a root grab should win. [Inference]

### Fallback that works everywhere: read the key below the compositor

A small daemon can read `/dev/input/event*` directly. The kernel sends each event to every reader unless one takes an exclusive grab ([evdev.c](https://github.com/torvalds/linux/blob/master/drivers/input/evdev.c)). [Doc] A page or browser cannot block this. [Inference]

- **triggerhappy** (0.5.0 in stable and testing) runs a command on a key press ([thd(1)](https://manpages.debian.org/trixie/triggerhappy/thd.1.en.html)). Its Debian service runs as `nobody` ([unit](https://sources.debian.org/src/triggerhappy/0.5.0-1.1/systemd/triggerhappy.service/)), so it needs a way to signal the user's session.
- **keyd** (2.5.0 in both) grabs the keyboard and can run a command, probably as root ([manual](https://github.com/rvaiya/keyd/blob/v2.5.0/docs/keyd.scdoc)).
- A custom listener needs access to input devices, which belong to the `input` group ([udev rules](https://github.com/systemd/systemd/blob/v257/rules.d/50-udev-default.rules.in)). Any program with that access can read every keystroke, passwords included. [Inference]
- Unless the daemon grabs the device, the page sees the key too. Pick a key services do not use, not Escape. [Inference]

## Options in detail

### labwc (recommended)

- Ships a session file, so it appears at the login screen ([files](https://packages.debian.org/trixie/amd64/labwc/filelist)). `labwc -S <command>` runs a program and ends the session when it exits ([labwc(1)](https://github.com/labwc/labwc/blob/0.20.3/docs/labwc.1.scd)). [Doc]
- `ForEach` can match a window by name and act on it, with a fallback if it is missing. The manual describes this as run-or-raise ([actions](https://github.com/labwc/labwc/blob/0.8.3/docs/labwc-actions.5.scd)). [Doc]
- Sketch, to be tested; `launcher` stands for the launcher's app ID:

  ```xml
  <keybind key="XF86HomePage">
    <action name="ForEach">
      <query identifier="launcher" />
      <then><action name="Focus" /><action name="Raise" /></then>
      <none><action name="Execute" command="launcher" /></none>
    </action>
  </keybind>
  ```

- If the launcher stays open full-screen, it is what appears when the browser closes. With no panel or wallpaper program, the worst case is a plain background. [Inference]
- Raising a window over a *fullscreen* browser needs a test. The fallback is to minimise or close the browser. [Unverified]

### sway

- Put the launcher on one workspace and the browser on another, then bind Home to `workspace`. For example: `bindsym --inhibited XF86HomePage workspace home`. [Inference, using documented commands in [sway(5)](https://github.com/swaywm/sway/blob/1.10.1/sway/sway.5.scd)]
- `swaymsg` lets the launcher control windows from code ([sway(1)](https://github.com/swaywm/sway/blob/master/sway/sway.1.scd)). [Doc]
- The project does not support NVIDIA's proprietary driver ([wiki](https://github.com/swaywm/sway/wiki)). Version 1.12 shows an on-screen warning unless started with `--unsupported-gpu` ([source](https://github.com/swaywm/sway/blob/1.12/sway/main.c)). [Doc]

### cage

- Shows one maximised application at a time and ends when its main program exits. Virtual-terminal switching is off unless `-s` is given ([manual](https://github.com/cage-kiosk/cage/blob/v0.3.1/cage.1.scd), [source](https://github.com/cage-kiosk/cage/blob/v0.3.1/cage.c)). [Doc]
- Handles no other keys ([seat.c](https://github.com/cage-kiosk/cage/blob/v0.2.0/seat.c)). When a window closes, focus returns to the previous one ([view.c](https://github.com/cage-kiosk/cage/blob/v0.2.0/view.c)). [Doc] So "Home" would mean an input daemon that closes the browser. [Inference]
- 0.3.1 lets outside tools raise a window; 0.2.0 does not ([0.3.1](https://github.com/cage-kiosk/cage/blob/v0.3.1/cage.c), [0.2.0](https://github.com/cage-kiosk/cage/blob/v0.2.0/cage.c)). [Doc] On testing, `wlrctl` (0.2.2) should be able to do this. [Inference]
- The Debian package has [no session file](https://packages.debian.org/trixie/amd64/cage/filelist), so we would write one. [Doc]

### gamescope

- Not in stable proper: [backports](https://packages.debian.org/trixie-backports/gamescope) and testing only, in `contrib`. [Doc]
- Lists only fixed Super-key shortcuts, and native Wayland apps need `--expose-wayland` ([README](https://github.com/ValveSoftware/gamescope/blob/master/README.md), [options](https://github.com/ValveSoftware/gamescope/blob/3.16.24/src/main.cpp)). [Doc]
- Its focus control and key-binding interface are built around Steam ([source](https://github.com/ValveSoftware/gamescope/blob/3.16.24/src/wlserver.cpp)). It offers little for video sites. [Inference]

### GNOME Kiosk

- Starts apps full-screen with no panels ([README](https://gitlab.gnome.org/GNOME/gnome-kiosk/-/blob/main/README.md)). `gnome-kiosk-script-session` adds a login session that runs a script ([files](https://packages.debian.org/trixie/all/gnome-kiosk-script-session/filelist)). [Doc]
- Its [configuration](https://gitlab.gnome.org/GNOME/gnome-kiosk/-/blob/main/CONFIG.md) covers window placement, not custom keys. Since version 50 it also disables virtual-terminal keys by default ([NEWS](https://gitlab.gnome.org/GNOME/gnome-kiosk/-/blob/main/NEWS)). [Doc]

### Full KDE or GNOME desktop

- Simplest if the machine already runs one: autostart the launcher full-screen. The desktop can show briefly at login and whenever the launcher crashes or closes. [Inference]
- **Plasma Bigscreen** is KDE's own TV interface with remote and HDMI-CEC support ([README](https://invent.kde.org/plasma/plasma-bigscreen)). It is in testing, not stable. It includes a script that swaps between normal Plasma and the TV view without logging out ([script](https://invent.kde.org/plasma/plasma-bigscreen/-/blob/master/bin/plasma-bigscreen-swap-session)). [Doc] It overlaps heavily with this project.

### X11

- Works on Debian 13, but is a shrinking path. GNOME's compositor dropped its X11 backend in version 50 ([NEWS](https://gitlab.gnome.org/GNOME/mutter/-/blob/main/NEWS)). KDE will drop its X11 session in 6.8, with support into early 2027 ([KDE](https://blogs.kde.org/2025/11/26/going-all-in-on-a-wayland-future/)). [Doc]
- Openbox and Xorg remain packaged in testing. X11 is best kept as a fallback for older NVIDIA cards. [Inference]

## Login and getting back to the desktop

| Login manager | Stable / testing | Autologin | After the session ends |
|---|---|---|---|
| **greetd** | 0.10.3 / 0.10.3 | `[initial_session]` with `command` and `user` | Runs `default_session`, the login prompt; autologin is once per boot ([manual](https://sources.debian.org/src/greetd/0.10.3-4/man/greetd-5.scd/)) |
| **SDDM** (KDE) | 0.21.0 / 0.21.0 | `[Autologin]` with `User` and `Session` | Login screen, unless `Relogin=true` ([wiki](https://wiki.debian.org/SDDM)) |
| **GDM** (GNOME) | 48.0 / 51.2 | `AutomaticLoginEnable`, `AutomaticLogin` in `/etc/gdm3/daemon.conf` ([wiki](https://wiki.debian.org/GDM)) | Login screen; autologin runs once ([source](https://gitlab.gnome.org/GNOME/gdm/-/blob/48.0/daemon/gdm-manager.c)) |
| **LightDM** | 1.32.0 / 1.33.1 | `autologin-user`, `autologin-session` ([config](https://github.com/canonical/lightdm/blob/main/data/lightdm.conf)) | Login screen [Inference] |

Keep whichever login manager is installed; all four can start a custom session. [Inference]

Ways out to the desktop [Inference]:

1. **"Exit to desktop" in the launcher** ends the session, then the login screen offers the desktop. Simple and reliable.
2. **A wrapper session** runs the launcher and, on a chosen exit code, starts the desktop instead. No login screen, but it needs careful testing.
3. **Ctrl+Alt+F-key** to a text console, as an emergency exit. Do not rely on it in cage without `-s`, or in GNOME Kiosk 50 and later.

## Boot splash handover

- Plymouth (24.004.60 stable, 26.134.222 testing) needs kernel display support, which is on by default for Intel, AMD and Nouveau ([wiki](https://wiki.debian.org/plymouth)). [Doc]
- **GDM** takes over from Plymouth itself and asks it to leave the splash image up ([source](https://gitlab.gnome.org/GNOME/gdm/-/blob/48.0/daemon/gdm-manager.c)), so it is the likeliest to look smooth. [Doc; the last part is Inference]
- **greetd** waits for Plymouth to quit ([unit](https://sources.debian.org/src/greetd/0.10.3-4/greetd.service/)). **SDDM** starts after its quit service ([unit](https://github.com/sddm/sddm/blob/develop/services/sddm.service.in)). [Doc] Expect a short black screen or console with either. [Inference]
- A truly seamless boot is [Unverified] on every option.

## Graphics

- **Intel and AMD:** Mesa is 25.0.7 in stable, 26.1.6 in backports and 26.3.3 in testing ([archive](https://api.ftp-master.debian.org/madison?package=mesa-vulkan-drivers&s=stable,stable-backports,testing)). AMD may need the non-free firmware packages for the splash ([wiki](https://wiki.debian.org/plymouth)). [Doc] We found no blocker for labwc, sway or cage. Very new GPUs may need the backports kernel and Mesa. [Inference]
- **NVIDIA, Debian's packages:** 550.163.01 in both stable and testing; experimental only has 555.58 ([archive](https://api.ftp-master.debian.org/madison?package=nvidia-driver&s=stable,testing,experimental)). The Debian wiki says they have not been updated in ages, support cards only up to the RTX 40 series, and do not build on backports kernels ([wiki](https://wiki.debian.org/NvidiaGraphicsDrivers)). [Doc]
- **NVIDIA and Wayland:** the wiki requires `nvidia-drm` options `modeset=1` and `fbdev=1`, plus preserved video memory for the proprietary modules. [Doc] Explicit sync for Wayland arrived in 555.58 ([GamingOnLinux](https://www.gamingonlinux.com/2024/06/nvidia-driver-555-58-released-as-stable-bringing-wayland-explicit-sync/), quoting the release notes), so Debian's 550 lacks it. Flicker is a risk. [Inference]
- **NVIDIA's own packages** are newer. The wiki warns that the `.run` installer can conflict with Debian, and says NVIDIA's apt repository covers Debian 10 to 13. [Doc]

## Sleep and wake

- **Every option:** systemd-logind handles the power and sleep keys by default (power off and suspend). It does nothing on idle by default ([logind.conf](https://github.com/systemd/systemd/blob/v257/man/logind.conf.xml)). [Doc]
- **labwc, sway, cage:** no built-in power management. Add `swayidle` (1.8.0 stable, 1.9.1 testing), which runs commands on idle, before sleep and after resume ([swayidle(1)](https://manpages.debian.org/trixie/swayidle/swayidle.1.en.html)). [Doc] No lock screen appears after wake unless we add one. [Inference]
- **KDE and GNOME:** have their own idle, sleep and lock settings. Turn off lock-on-wake for sofa use. [Inference]
- **GNOME Kiosk:** gained screensaver and power support in 51 ([NEWS](https://gitlab.gnome.org/GNOME/gnome-kiosk/-/blob/main/NEWS)); 48 needs its own arrangement. [Doc; the last part is Inference]
- **TVs can look unplugged when switched off.** labwc documents displays that disconnect and reconnect after losing signal, with a workaround ([config](https://github.com/labwc/labwc/blob/0.20.3/docs/labwc-config.5.scd)). [Doc] One labwc user got a black screen after turning a TV back on ([Screenly forum](https://forums.screenly.io/t/rasp-5-bookworm-labwc-blanking-screen/6604)). [User]
- **NVIDIA:** suspend needs extra driver settings ([wiki](https://wiki.debian.org/NvidiaGraphicsDrivers)). [Doc] KDE developers attributed one HDMI TV wake failure to the NVIDIA driver ([bug 505356](https://bugs.kde.org/show_bug.cgi?id=505356)). [User] Sway's wiki warns that powering off NVIDIA-attached screens can freeze hybrid-graphics machines ([wiki](https://github.com/swaywm/sway/wiki)). [Doc]

## Recommendation

1. Add a "TV" login session running labwc, and leave the existing desktop installed as a second session.
2. Keep the launcher open for the whole session. Open each service as a separate full-screen browser window.
3. Bind one dedicated key to "raise the launcher". Avoid Escape and media keys that services use.
4. If the compositor binding proves unreliable, add an input daemon rather than changing compositor.
5. Choose the final setup once the hardware is known. With an NVIDIA card, settle the driver first.

## To check on the machine

- Debian release, GPU, current desktop and login manager.
- What the chosen key sends, and that it reaches labwc while each service is full-screen.
- That the launcher rises above a full-screen browser without a flash.
- The Home key while a test page holds Keyboard Lock, in both a normal and an `--app` window.
- Boot, exit to desktop, suspend and wake, and turning the TV off and on.
