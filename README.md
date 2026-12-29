# Linux TV Big Picture

A sofa-friendly launcher that turns a Debian machine into a TV box. It adds a **TV** session to the login screen, which shows your streaming services full screen. One key brings you back from any of them.

It has been tested on Debian 12 and 13 with a virtual screen and stand-in sites, using Chromium on both and Google Chrome on Debian 13. It has not yet been tested on a real TV, with the real services, or with a real login screen, sleep and wake.

## Install

You need Debian 12 or later, and [Google Chrome](https://www.google.com/chrome/). Most services won't play video in Chromium.

1. Build the package. This works on Debian, or on any computer with Docker:

   ```bash
   packaging/build-deb.sh
   ```

2. Copy `dist/linux-tv_0.1.0_all.deb` to the TV machine and install it there:

   ```bash
   sudo apt install ./linux-tv_0.1.0_all.deb
   ```

3. Look for problems on that machine:

   ```bash
   linux-tv check
   ```

4. Log out. On the login screen, choose the **TV** session and log in.

Sign in to each service the first time you open it. Every service remembers its own sign-in.

### Start straight into the launcher

```bash
sudo linux-tv-autologin enable YOUR_USER_NAME
```

This works with the GDM, SDDM and LightDM login screens. **Anyone who turns the machine on can then use your account and your streaming services without a password.** To undo it:

```bash
sudo linux-tv-autologin disable
```

## Use

| Key | On Home | In a service |
| --- | --- | --- |
| Arrow keys | Move | Whatever the service uses them for |
| Enter | Open | |
| Windows key, or the Home button on media keyboards | | Return Home |
| Escape or Backspace | Go back, or stop opening a service | |
| Delete | Close a service that is still open | |
| Volume keys | Change the volume | Change the volume |
| Ctrl+Alt+Delete | Leave the TV session | Leave the TV session |

The mouse works everywhere too.

Going Home pauses the service and leaves it open, so you can go straight back. Opening another service closes it. Spotify is set to keep playing.

**Exit to desktop** ends the session and shows the login screen, where you can choose your normal desktop.

## Settings

Edit `~/.config/linux-tv/settings.toml`. The file explains each setting. You can add, hide and reorder services, and change the Home key, text size and screen scale. If you make a mistake, Home says what's wrong and keeps the last settings that worked.

## Picture quality

The services decide this, not the launcher, and some send lower quality to Linux. Prime Video is limited to standard definition, and Disney+ may be about 480p. See the [research](https://github.com/evanrianto/linux-tv-bigpicture/blob/research/service-support/docs/research/service-support.md).

## When something goes wrong

The launcher's log:

```bash
journalctl -t linux-tv -b
```

If the screen is stuck, Ctrl+Alt+Delete leaves the session.

## Develop

[GLOSSARY.md](GLOSSARY.md) explains the terms, and [docs/adr](docs/adr) the main design choices.

```bash
PYTHONPATH=src python3 -m unittest discover -s tests/unit
```

To look at Home in an ordinary browser on any computer, run this and open the address it prints:

```bash
PYTHONPATH=src python3 tests/preview.py
```

These need Docker. The first runs whole sessions with real key presses, and the second installs the package on a clean Debian:

```bash
tests/debian/run.sh
```

```bash
tests/debian/install_test.sh trixie
```
