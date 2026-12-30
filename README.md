# Larptuber

A small, click-through Fugi Reactive desktop overlay for Linux (KDE Plasma Wayland) and Windows. No OBS or streaming required.

Uses your own [Fugi Reactive](https://reactive.fugi.tech/) browser-source URL and Chromium via Qt WebEngine. Discord or Vesktop must be running. Not affiliated with Fugi or Discord.

## How to set up Larptuber

### 1. Set up Fugi Reactive

1. Open [Fugi Reactive](https://reactive.fugi.tech/) and log in with Discord.
2. Unless you know what you’re doing, just make a custom source with **Everyone Else** in it.
3. Copy the browser-source URL for that custom source.
4. Keep Discord or Vesktop open and join a voice channel.

### 2. Install Larptuber

Download the appropriate package from [GitHub Releases](https://github.com/MilkMGN/larptuber-fugi/releases/latest).

#### Windows (x64)

- Download `larptuber-windows-x64.zip`.
- Extract the entire ZIP into a folder.
- Run `Larptuber.exe`.

#### Linux (KDE Plasma Wayland)

Download `larptuber-linux-fedora45-x86_64.tar.gz`, then run:

```bash
tar -xzf larptuber-linux-fedora45-x86_64.tar.gz
cd larptuber-linux
bash install.sh
~/.local/bin/larptuber
```

Larptuber will also appear in your application launcher. The Linux binary targets Fedora 45-compatible systems, including matching Bazzite installations, and requires the Qt WebEngine, KDE layer-shell, GTK and AppIndicator runtime dependencies. Other distributions may need to build from source.

### 3. Configure your overlay

Open Larptuber from the system tray and select **Settings**.

- Paste your Fugi browser-source URL.
- Choose the monitor you want to display it on.
- Adjust width, height, opacity, horizontal and vertical alignment, and margins.
- Select **Save**.

Layout changes preview live. Left and right alignment hug the selected edge; use the margins to control spacing. Save keeps your changes, Cancel restores the original layout, and changing the URL or monitor reconnects the overlay.

The overlay is click-through, so you can use the applications behind it normally. Allow up to 30 seconds for Fugi to connect. You can hide, reload, or quit the overlay from its tray menu.

> Your browser-source URL is private. It stays in your local configuration and is never uploaded by Larptuber.

**Note:** Linux has been tested on Bazzite with KDE Wayland. Windows is experimental and has passed a startup smoke test; live Discord integration still needs verification. On Windows, use windowed or borderless fullscreen if an exclusive fullscreen game covers the overlay.

## Building from source

### Linux

Requires KDE Plasma Wayland, Qt 6 QML, Qt WebEngine, a C++17 compiler with CMake, KDE layer-shell-qt QML module, Python 3, GTK 3/PyGObject, AppIndicator3, and optionally kscreen-doctor for monitor selection. On Fedora/Bazzite the relevant packages are typically `qt6-qtbase-devel`, `qt6-qtdeclarative-devel`, `qt6-qtwebengine-devel`, `gcc-c++`, `cmake`, `layer-shell-qt`, `python3-gobject`, and `libappindicator-gtk3`. Use packages matching the installed Qt versions.

```bash
git clone https://github.com/MilkMGN/larptuber-fugi.git
cd larptuber-fugi
bash install.sh
~/.local/bin/larptuber
```

For immutable setups, build against matching system Qt libraries in a compatible build environment and run `bash install.sh --host /path/to/larptuber-host`. Do not disable the Chromium sandbox.

### Windows

```powershell
py -m pip install -r requirements-windows.txt
py windows.py
```

## Privacy

Your private source URL stays in your local configuration and is used by the local renderer to load Fugi. No telemetry, tokens, account details, avatars, or personal source URLs are committed to this repository. The embedded page contacts Fugi and local Discord RPC as designed by Fugi. The browser profile is off-the-record. Do not share your source URL.

## Tests

```sh
python3 -m unittest -v
```

Initial live testing: Bazzite KDE/Wayland, Qt 6 WebEngine. Wayland protocol tests confirmed both physical monitors receive the requested output and input-region settings. Other desktops and distros are not yet verified. Windows is experimental.
