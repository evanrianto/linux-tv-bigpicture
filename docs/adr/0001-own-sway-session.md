# Run the launcher in its own sway session

The launcher runs as a separate login session on sway, a minimal Wayland window manager. Home and each service get a workspace of their own, and the Home key is a sway key binding that switches workspace.

We rejected running inside the normal desktop, because the desktop can show through, and KDE lets a web page take over every key, including Home. Plasma Bigscreen would have supplied most of this, but it isn't in Debian stable and has its own look. labwc was the closest alternative. sway won because workspaces make returning Home a single switch, and its socket lets the launcher follow every window.

The cost is that nothing a desktop normally provides comes for free, such as volume keys. sway also doesn't support NVIDIA's own driver, so the session starts it with `--unsupported-gpu` on those machines.
