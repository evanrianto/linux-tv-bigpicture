# Existing launchers: how close do they get?

Checked 2026-12-29 by reading documentation, source code, bug trackers and package indexes. **Nothing was installed or run**, so no verdict below is a test result.

## Summary

No existing tool is documented to meet all four "smooth" requirements on Debian stable.

- **Plasma Bigscreen is the closest fit.** It is a whole TV session with arrow-key navigation, rebindable system-wide Home shortcuts, web-app tiles and a sleep button. It is not in Debian 13 (stable), only in testing and unstable.
- **Flex Launcher is the closest small launcher.** It is a single row of tiles with a sleep command. The window manager has to supply the Home key, and its own guide does that by closing the service.
- **Kodi and Steam Big Picture** are mature, but built around their own media or games. A browser is an outside window to both, and neither documents a keyboard key that returns from it.
- **LinuxTV** is the nearest match in purpose (tiles that open streaming sites in a kiosk browser, on Debian 13). It is a young, mostly one-person project with no licence file, and its keyboard has no Home key while a service is open.

For every candidate, the session around the launcher (compositor or window manager, global shortcut, login, lock screen, wake settings) decides requirements 1, 2 and 4 at least as much as the launcher does.

## How to read this

- **[Fact]**: stated in project docs, source code or a package index.
- **[Report]**: a user's bug report or forum post, not reproduced here.
- **[Inference]**: my conclusion from the facts.

Verdicts: **Yes** = supported by docs or source. **Partly** = needs extra setup or has a known gap. **No** = missing or contradicted. None has been confirmed on hardware.

The four requirements: (1) the desktop never shows; (2) one key always returns Home; (3) Home is instant and fluid; (4) sleep and wake from the sofa.

## Comparison

| | Plasma Bigscreen | Flex Launcher | Kodi | Steam Big Picture | LinuxTV |
|---|---|---|---|---|---|
| Debian 13 (stable) | Not packaged | Upstream `.deb` only | 21.2 | Installer, in `contrib` | Own ISO or setup script |
| Debian testing | 6.7.4 | Upstream `.deb` only | 21.3 | Installer, in `contrib` | Not packaged |
| Latest stable release | 6.8.4, Dec 2026 | 2.2, Nov 2024 | 21.3, Oct 2025 | Client update, 22 Dec 2026 | Rolling `latest`; ISO 16 Oct 2026 |
| Maintenance | Active, KDE release cycle | Bug fixes only | Active; 22.0 at RC2 | Active, closed source | Active, mostly one author |
| Opens services by | Web-app tiles or any desktop app | Any command | Shell command, needs a custom menu entry | Non-Steam shortcut | Kiosk browser tiles |
| Arrow keys, Enter, Back | Yes | Left/right, Enter, Backspace | Yes | Mostly; text entry problems reported | Yes, but Esc on Home offers to quit |
| 1. No desktop visible | Partly | Partly | Partly | Partly | Partly |
| 2. One key Home | **Yes**, with a rebindable key | Partly, via window manager | No, needs window manager | No, needs window manager | No for keyboard |
| 3. Instant, fluid Home | Partly (unmeasured) | Partly (little animation) | Partly (unmeasured) | Partly (lag reports) | Partly (unmeasured) |
| 4. Sleep and wake | Partly (sleep yes; lock on wake) | Partly (sleep yes; wake bug report) | Partly (sleep yes) | Partly (sleep yes) | No as shipped |

Package versions come from Debian's archive query service: [plasma-bigscreen](https://api.ftp-master.debian.org/madison?package=plasma-bigscreen), [kodi](https://api.ftp-master.debian.org/madison?package=kodi), [steam-installer](https://api.ftp-master.debian.org/madison?package=steam-installer), [flex-launcher](https://api.ftp-master.debian.org/madison?package=flex-launcher) (no result).

## Plasma Bigscreen

**Debian**
- [Fact] In oldstable (5.27.5), testing and unstable (6.7.4) and experimental (6.8.4). Absent from stable, with no backport listed ([tracker](https://tracker.debian.org/pkg/plasma-bigscreen), [archive query](https://api.ftp-master.debian.org/madison?package=plasma-bigscreen)).
- [Fact] The testing package needs Plasma 6.7 and Qt 6.10 to build ([debian/control](https://sources.debian.org/data/main/p/plasma-bigscreen/6.7.4-4/debian/control)). Stable has [Plasma 6.3.6](https://api.ftp-master.debian.org/madison?package=plasma-workspace) and [Qt WebEngine 6.8.2](https://api.ftp-master.debian.org/madison?package=qt6-webengine).
- [Inference] Backporting to stable means replacing much of the Plasma and Qt stack. Running Debian testing is the realistic route.

**Maintenance**
- [Fact] It was dropped from the Plasma 6 schedule because it had not been ported to Qt 6 in time; its developer proposed rejoining from 6.7 ([mailing list, Feb 2026](https://mail.kde.org/pipermail/plasma-devel/2026-February/123920.html)). It has been tagged with Plasma since, up to [v6.8.4](https://github.com/KDE/plasma-bigscreen/tags), whose commit is dated 1 Dec 2026.
- [Fact] A TV component library, a browser (Aura) and a player were released on [11 Nov 2026](https://plasma-bigscreen.org/2026/11/11/release/).

**Opening services**
- [Fact] It launches ordinary installed apps ([project site](https://plasma-bigscreen.org/)). Its settings can also create a tile from a name and URL, which runs its own web viewer ([source](https://github.com/KDE/plasma-bigscreen/blob/v6.8.4/kcms/webapps/webappmanager.cpp)).
- [Fact] That viewer uses [Qt WebEngine](https://github.com/KDE/plasma-bigscreen/blob/v6.8.4/webapp-viewer/main.cpp). Qt WebEngine plays DRM video only if the Widevine plugin is installed separately, and does not ship it ([Qt docs](https://doc.qt.io/qt-6/qtwebengine-features.html)).
- [Inference] For DRM services, a tile that starts Chrome in app mode is the safer route than the built-in viewer. Whether the built-in viewer plays each service is unverified.

**Keys**
- [Fact] The Meta key toggles a home overlay (a sidebar over the running app). The `HomePage` multimedia key minimises everything and shows the home screen. Both work system-wide ([shortcuts.cpp](https://github.com/KDE/plasma-bigscreen/blob/v6.7.4/containments/homescreen/plugin/shortcuts.cpp), [main.qml](https://github.com/KDE/plasma-bigscreen/blob/v6.7.4/containments/homescreen/package/contents/ui/main.qml)).
- [Fact] The home screen, overlay and search shortcuts can be changed in its [settings](https://github.com/KDE/plasma-bigscreen/blob/v6.8.4/kcms/bigscreen-settings/ui/main.qml).

**Customisation**
- [Fact] Tile order, wallpaper, colours and layout are adjustable ([project site](https://plasma-bigscreen.org/)). [Inference] Deeper changes mean patching QML and keeping up with Plasma releases.

**Verdicts**
1. *No desktop: Partly.* [Fact] It is its own session with a splash screen, maximises windows and hides decorations ([config.h](https://github.com/KDE/plasma-bigscreen/blob/v6.8.4/envmanager/config.h)). [Inference] So there is no ordinary desktop behind it, though its wallpaper may show while a service loads. [Report] On 6.8.4, Home showed only wallpaper after a restart until a mouse click; masking `xwaylandvideobridge` was a confirmed workaround ([bug 530216](https://bugs.kde.org/show_bug.cgi?id=530216)).
2. *One key: Yes,* from source. The service is minimised, not closed. Bind a key the keyboard actually has.
3. *Fluid: Partly.* [Inference] The interface contains many animations, and Home stays loaded. No measurements found.
4. *Sleep and wake: Partly.* [Fact] The power screen has a [Sleep button](https://github.com/KDE/plasma-bigscreen/blob/v6.8.4/shell/contents/logout/Logout.qml). [Fact] KDE locks the screen on resume by [default](https://github.com/KDE/kscreenlocker/blob/master/settings/kscreenlockersettings.kcfg); [Inference] that would have to be turned off to wake straight to Home. [Report] Automatic sleep after idle did not work, manual sleep did ([bug 524711](https://bugs.kde.org/show_bug.cgi?id=524711)).

## Flex Launcher

**Debian**
- [Fact] Not in the archive. Upstream offers an amd64 `.deb` stated to work on "Debian Bullseye and later" ([README](https://github.com/complexlogic/flex-launcher#linux)). Not tried on Debian 13.

**Maintenance**
- [Fact] Latest release [2.2, 24 Nov 2024](https://github.com/complexlogic/flex-launcher/releases). Latest commit [7 Jul 2026](https://github.com/complexlogic/flex-launcher/commits/master), a freeze fix that is not in a release. No new features are planned ([README](https://github.com/complexlogic/flex-launcher#development-status)).
- [Fact] Its successor, [big-launcher](https://github.com/complexlogic/big-launcher), says it is not ready for release. Last push: Aug 2025.

**Opening services**
- [Fact] Each tile runs a command; the guide recommends Chrome or Chromium in full screen ([setup guide](https://github.com/complexlogic/flex-launcher/blob/master/docs/setup.md)).
- The same guide opens YouTube's TV interface by sending a smart-TV user agent, which it describes as circumventing Google's block. That sits badly with "official site, no workarounds".

**Keys**
- [Fact] Left and right move, Enter selects, Backspace goes back, Esc quits ([README](https://github.com/complexlogic/flex-launcher#controls)). [Inference] Eight services sit in one scrolling or paged row, not a grid.
- [Fact] The return-from-app hotkey is Windows only; Linux users are told to use their window manager ([configuration](https://github.com/complexlogic/flex-launcher/blob/master/docs/configuration.md)).

**Customisation**
- [Fact] Menus, icons, backgrounds, layout and commands live in an INI file ([configuration](https://github.com/complexlogic/flex-launcher/blob/master/docs/configuration.md)). [Inference] Changing the interaction model means changing C code.

**Verdicts**
1. *No desktop: Partly.* [Fact] It can show a black screen while a service starts, and its guide builds a bare Openbox session on Debian Bookworm or later with only a black background behind it ([Linux setup](https://github.com/complexlogic/flex-launcher/blob/master/docs/setup_linux.md)). [Inference] Boot text and auto-login still need hiding.
2. *One key: Partly.* [Fact] The guide binds F10 in Openbox to *close* the active window ([Linux setup](https://github.com/complexlogic/flex-launcher/blob/master/docs/setup_linux.md#keybinds)). [Inference] That loses the playback page. Raising the launcher instead needs a custom binding.
3. *Fluid: Partly.* [Inference] It is a small native program that stays running, so it should respond quickly, but a keyword search of its main source found no tile or selection animation. [Report] A freeze after returning from an app was reported on Windows ([issue 97](https://github.com/complexlogic/flex-launcher/issues/97)).
4. *Sleep and wake: Partly.* [Fact] `:sleep` runs `systemctl suspend` ([source](https://github.com/complexlogic/flex-launcher/blob/master/src/platform/unix.h)). [Report] One user sometimes saw the desktop instead of the launcher after waking; the platform is not stated ([issue 71](https://github.com/complexlogic/flex-launcher/issues/71)).

## Kodi

**Debian**
- [Fact] 20.1 in oldstable, 21.2 in stable, 21.3 in testing and unstable, 22.0 RC2 in experimental ([archive query](https://api.ftp-master.debian.org/madison?package=kodi)).

**Maintenance**
- [Fact] Latest stable release 21.3, 31 Oct 2025; 22.0 RC2, 10 Nov 2026 ([releases](https://github.com/xbmc/xbmc/releases)). Commits land daily.

**Opening services**
- [Fact] `System.Exec` runs a command, but it [minimises Kodi first](https://github.com/xbmc/xbmc/blob/21.3-Omega/xbmc/interfaces/builtins/SystemBuiltins.cpp).
- [Fact] The [official add-on listing for Kodi 21](https://mirrors.kodi.tv/addons/omega/) has a YouTube add-on. I found no add-on ID containing Netflix, Disney, Prime, Amazon, Crunchyroll or Spotify, and no browser launcher.
- [Inference] Third-party add-ons that play services inside Kodi are not the services' own interfaces, so they fall outside the brief. What remains is Kodi as a tile menu for a browser, configured by hand or through a custom add-on or skin.

**Keys**
- [Fact] Arrows, Enter and Backspace work by default, and the browser-home and homepage keys open Kodi's Home ([keymap](https://github.com/xbmc/xbmc/blob/21.3-Omega/system/keymaps/keyboard.xml)). [Inference] These apply only while Kodi has focus, not while a browser is in front.

**Customisation**
- [Inference] Skins and add-ons allow extensive changes, but the result still carries a media library this project does not need.

**Verdicts**
1. *No desktop: Partly.* [Fact] A [standalone script](https://github.com/xbmc/xbmc/blob/21.3-Omega/tools/Linux/kodi-standalone.sh.in) exists. [Inference] Because Kodi minimises before the browser appears, whatever is behind it shows. Without a compositor or window manager there is nowhere for a browser to open.
2. *One key: No.* Needs a window-manager shortcut.
3. *Fluid: Partly.* [Inference] A mature TV interface; no measurements found, and restore-from-minimised is untested.
4. *Sleep and wake: Partly.* [Fact] `Suspend` is built in ([source](https://github.com/xbmc/xbmc/blob/21.3-Omega/xbmc/interfaces/builtins/SystemBuiltins.cpp)), and the sleep and power keys open the power menu ([keymap](https://github.com/xbmc/xbmc/blob/21.3-Omega/system/keymaps/keyboard.xml)). [Inference] If Kodi's idle timer is on, check that it does not suspend during browser playback.

## Steam Big Picture with browser shortcuts

**Debian**
- [Fact] `steam-installer` is in `contrib` for oldstable, stable, testing and unstable ([archive query](https://api.ftp-master.debian.org/madison?package=steam-installer)).
- [Fact] Gamescope, the compositor used in SteamOS-style sessions, is available to stable only through backports `contrib` ([archive query](https://api.ftp-master.debian.org/madison?package=gamescope)).

**Maintenance**
- [Fact] Closed source and updates itself. Latest client update found: [22 Dec 2026](https://steamstore-a.akamaihd.net/news/externalpost/steam_community_announcements/1852363463752863). [Inference] The interface can change without your choosing.

**Opening services**
- [Report] Users add a browser as a non-Steam shortcut with the site address as an argument ([forum](https://steamcommunity.com/discussions/forum/1/541906989390012087/)). The examples are old and for Windows.

**Keys**
- [Fact] Keyboard and mouse are supported ([Valve](https://store.steampowered.com/bigpicture)), and the [13 Oct 2026 update](https://steamstore-a.akamaihd.net/news/externalpost/steam_community_announcements/1846651706672667) added keyboard hints in the footer.
- [Report] Typing on a physical keyboard moved the on-screen keyboard's selection instead ([issue 11308](https://github.com/ValveSoftware/steam-for-linux/issues/11308), open since 2024).
- [Report] The overlay shortcut never works in Electron apps on an ordinary Linux desktop, but does inside Gamescope ([issue 14079](https://github.com/ValveSoftware/steam-for-linux/issues/14079), Dec 2026). [Inference] A Chromium shortcut probably behaves the same way.

**Customisation**
- [Fact] Custom [screensavers and startup movies](https://steamstore-a.akamaihd.net/news/externalpost/steam_community_announcements/1846651706672667) are supported. [Inference] The layout is Valve's, with the store and game library always present.

**Verdicts**
1. *No desktop: Partly.* [Inference] Possible inside a dedicated Gamescope session, which has to be assembled on Debian. [Report] In such a session "Switch to Desktop" can lock up the interface ([issue 14010](https://github.com/ValveSoftware/steam-for-linux/issues/14010)).
2. *One key: No.* No documented keyboard key found that returns from a browser shortcut.
3. *Fluid: Partly.* [Report] Lag after reopening Big Picture ([issue 13278](https://github.com/ValveSoftware/steam-for-linux/issues/13278), closed).
4. *Sleep and wake: Partly.* [Report] The power menu includes Suspend ([issue 14010](https://github.com/ValveSoftware/steam-for-linux/issues/14010)). [Report] Big Picture became unreachable after a suspected monitor sleep under one compositor ([issue 14082](https://github.com/ValveSoftware/steam-for-linux/issues/14082)).

## LinuxTV (guruswarupa)

Not related to the older linuxtv.org driver project.

**Debian**
- [Fact] Not packaged. It ships an ISO whose build script targets [Debian trixie](https://github.com/guruswarupa/LinuxTV/blob/5a27686eecdc33479cf6c6238ea1809af9871c75/iso-builder/build-iso.sh), and a setup script for Debian-based systems ([desktop README](https://github.com/guruswarupa/LinuxTV/blob/5a27686eecdc33479cf6c6238ea1809af9871c75/linuxtvdesktop/README.md)).

**Maintenance**
- [Fact] Created Apr 2026, last commit 18 Oct 2026, 36 stars, nearly all commits by one person ([repository](https://github.com/guruswarupa/LinuxTV)). ISO dated [16 Oct 2026](https://sourceforge.net/projects/linuxtv/).
- [Fact] I found no licence file, and GitHub detects none, although the project calls itself open source. [Inference] Adapting or republishing its code needs the author's permission first.

**Opening services**
- [Fact] Starts Chromium, Brave or Chrome with `--kiosk --app=URL`, or Firefox with `--kiosk` ([launcher.py](https://github.com/guruswarupa/LinuxTV/blob/5a27686eecdc33479cf6c6238ea1809af9871c75/linuxtvdesktop/launcher.py)).

**Keys**
- [Fact] Arrows, Enter and Esc work on Home; Esc there asks whether to close the launcher ([desktop README](https://github.com/guruswarupa/LinuxTV/blob/5a27686eecdc33479cf6c6238ea1809af9871c75/linuxtvdesktop/README.md)).

**Customisation**
- [Fact] Services and effects are set in YAML; the interface is Qt Quick with a Python back end (same README).

**Verdicts** (from [launcher.py](https://github.com/guruswarupa/LinuxTV/blob/5a27686eecdc33479cf6c6238ea1809af9871c75/linuxtvdesktop/launcher.py) unless noted)
1. *No desktop: Partly.* [Fact] It runs on bare X with Openbox and has a boot splash. [Fact] The launcher hides itself before starting the browser. [Inference] An empty background may flash.
2. *One key: No for keyboard.* [Fact] While a service is open, the phone remote's Home is passed to the browser as Alt+Home or Home; returning uses a separate "Close App" action. I found no global keyboard shortcut.
3. *Fluid: Partly.* [Fact] It has focus effects and a reduced-effects mode. No measurements found.
4. *Sleep and wake: No as shipped.* [Fact] The ISO [masks the system sleep targets](https://github.com/guruswarupa/LinuxTV/blob/5a27686eecdc33479cf6c6238ea1809af9871c75/iso-builder/config/includes.chroot/usr/local/bin/disable-sleep.sh). [Inference] This is reversible.

## Other candidates, checked briefly

| Project | Status | Why it is not a main candidate |
|---|---|---|
| [HTPC Launcher](https://github.com/murilosalviati/htpc-launcher) | First published Nov 2026; beta 15, 2 Dec 2026; GPL-3.0 | Gamepad-driven GNOME extension that names Debian as supported. Returns Home and resumes running apps, which is the desired behaviour, but its documented Home shortcut is a gamepad combination. Keyboard support unverified. |
| [Couch Potato](https://github.com/therealtaco/couch-potato) | 1.1.0, 2 Dec 2026; Unlicense | Keyboard navigation, rows and a Sleep entry, but built and tested only on Arch with X11, on one machine. |
| [Strange Media (pilauncher)](https://github.com/dirkstrange/pilauncher) | No releases; last push Sep 2026; GPL-3.0 | Very close in design: one Chromium kiosk window and profile per service, with labwc handling hotkeys. Requires a Raspberry Pi 5. Useful as a reference. |
| [Couchdogs](https://github.com/citizenjc/couchdogs) | 0.1.0, "early" | A Docker-based home-server console for games and streaming to other screens; much wider than this project. |
| [Pegasus](https://github.com/mmatyas/pegasus-frontend) | Active; rolling builds | A game-library front end, and games are out of scope. |

## What affects every option

- **Wake.** [Fact] Linux enables wake by default for USB keyboards that support the boot protocol ([kernel source](https://github.com/torvalds/linux/blob/master/drivers/hid/usbhid/hid-core.c)). [Inference] Firmware, USB power during sleep and the type of wireless receiver still decide whether it works, so only the real machine can answer this.
- **Turning the TV on or off** is separate from waking the computer. No candidate was checked for that.
- **DRM playback and picture quality** depend on the browser and the service, not the launcher. Not covered here.
- **Navigation inside a service** belongs to that service's site. A launcher makes Home work with arrow keys, not Netflix.

## Trade-offs

| Route | What you gain | What it costs |
|---|---|---|
| Use Plasma Bigscreen | Home key, session, settings and sleep already exist and are maintained | Debian testing or a large backport; a full Plasma session; KDE's design; young since its return, with open bugs |
| Combine Flex Launcher with a minimal window manager | Small, configurable, no launcher code to write | Single row, little animation; you own the Home key, session and wake setup; no new features upstream |
| Adapt LinuxTV | Closest in purpose; already uses kiosk tiles on Debian 13 | No licence; X11; Home key, sleep and hand-over need work; depends on one author |
| Use Kodi or Steam | Mature, polished interface | Serves a different purpose; Home key and window hand-over still have to be built |
| Build a launcher | Exact control of look, animation, Home behaviour and hand-over | You write and maintain it, and still need the same session, shortcut and wake work as the Flex route |

[Inference] Building replaces the tile screen, which is the smaller part. The session work is common to every route except Bigscreen, which supplies most of it.

## Not verified

- Everything that needs hardware: visible flashes, response time, smoothness, suspend and wake.
- Whether Bigscreen's web viewer plays each service, and whether its Home shortcuts work over a full-screen Chrome window.
- Whether Flex Launcher's `.deb` installs and runs on Debian 13.
- Current keyboard shortcuts in Steam Big Picture. Valve's [help page](https://help.steampowered.com/en/faqs/view/3725-76D3-3F31-FB63) returned no article text. A [forum post](https://steamcommunity.com/discussions/forum/1/4030224579615269667) mentions Ctrl+1 for the Steam menu.
- Kodi's wiki refused automated access, so Kodi claims come from source code.
- The smaller projects were judged mainly from their READMEs. The search was not exhaustive.
