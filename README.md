# Larptuber
A small, click-through Fugi Reactive desktop overlay for KDE Plasma on Wayland. No OBS or streaming required.

Uses the user's own [Fugi Reactive](https://reactive.fugi.tech/) browser-source URL and Chromium via Qt WebEngine, with KDE's layer-shell protocol. Discord/Vesktop must be running. Not affiliated with Fugi or Discord.

## Linux (KDE Plasma Wayland)
Requires KDE Plasma Wayland, Qt 6 QML, Qt WebEngine and a C++17 compiler with CMake, KDE layer-shell-qt QML module, Python 3, GTK 3/PyGObject, AppIndicator3, and optionally kscreen-doctor for monitor selection. On Fedora/Bazzite the relevant packages are typically `qt6-qtbase-devel`, `qt6-qtdeclarative-devel`, `qt6-qtwebengine-devel`, `gcc-c++`, `cmake`, `layer-shell-qt`, `python3-gobject`, and `libappindicator-gtk3`. Bazzite ships most of these; use its supported package layering process for missing dependencies, then reboot if necessary. Use packages matching the installed Qt versions. Do not disable the Chromium sandbox.

```sh
git clone https://github.com/MilkMGN/larptuber-fugi.git
cd larptuber-fugi
bash install.sh
larptuber
```

Open **Settings** from the system tray, paste your group browser-source URL, select a monitor, and adjust width/height, alignment, opacity and margins. Geometry, opacity and alignment preview live. Left/right alignment places Fugi’s characters against the selected edge rather than centering them inside the canvas; margins control the spacing. Save persists the changes, Cancel restores the original layout. Changes to the source URL or monitor reconnect on Save. The tray also lets you hide/show, reload, or quit. Defaults to a compact 700×160 logical-pixel view, bottom-right. If the display disconnects, the default screen is used on reload.

The native Qt host is compiled by the installer and passes a real QScreen pointer to KDE layer-shell, ensuring correct placement on stacked or side-by-side monitors. For immutable setups, build against matching system Qt libraries in a compatible build environment and run `bash install.sh --host /path/to/larptuber-host`. Some Fugi sources take 15–30 seconds to connect to the local Discord client.

## Windows (experimental)
Download and extract the entire Windows x64 ZIP from Releases, then run `Larptuber.exe`. It uses Qt WebEngine and a transparent, always-on-top, click-through Qt window rather than KDE layer shell. Configure it in the system tray just like Linux. Discord must be running. Fullscreen exclusive games may cover any desktop overlay; windowed or borderless fullscreen is recommended. The packaged Windows startup smoke test checks loading, not actual Discord/Fugi integration or visual behavior on a Windows desktop.

To run from source on Windows:
```powershell
py -m pip install -r requirements-windows.txt
py windows.py
```

## Privacy
Your private source URL is stored only in the local configuration file (mode 0600), and in a temporary QML file accessible to your user. No telemetry, tokens, account details, avatars, or personal source URLs are committed to this repository. The embedded page contacts Fugi and local Discord RPC as designed by Fugi. Browser profile is off-the-record. Do not share your source URL.

## Tests
```sh
python3 -m unittest -v
```
Initial live testing: Bazzite KDE/Wayland, Qt 6 WebEngine. Wayland protocol tests confirmed both physical monitors receive the requested output and input-region settings. Other desktops and distros are not yet verified. Windows is experimental.

