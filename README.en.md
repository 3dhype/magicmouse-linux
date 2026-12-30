# magicmouse-linux

[Nederlands](README.md) · **English**

A settings window for the **Apple Magic Mouse** on Linux (X11, tested with Cinnamon on Linux Mint). The program is
in Dutch on Dutch systems and in English everywhere else.

![Settings](afbeeldingen/window-en.png)

## What it does

- **Pointer:** speed, acceleration (adaptive or flat) and left-handed use.
- **Scrolling:** scrolling with your finger on or off, scroll speed, faster scrolling when you keep swiping,
  natural scrolling (like on a Mac) and horizontal scrolling.
- **Buttons:** a click in the middle as a middle click.
- **A drawing of the mouse** with numbered areas. It follows your settings, and the area you press lights up in
  the try-out box.
- **Bluetooth:** search, pair, connect, disconnect and forget, without a terminal.
- **Battery level** as an icon in the window and as a small mouse in the panel. The mouse fills up from the bottom:
  green, orange below 50% and red below 20%, with a lightning bolt while charging. Clicking it opens the settings.
- **System Settings:** on Linux Mint and other systems with Cinnamon, you choose whether the settings also appear
  [in System Settings](#separate-window-or-in-system-settings).

![Mouse icon in the panel](afbeeldingen/paneel.png)

Changes take effect immediately and are saved in `~/.config/magicmouse-linux/instellingen.json`. At login and
whenever the mouse connects, `magicmouse-achtergrond` applies them again; otherwise Cinnamon puts its own mouse
settings back on every mouse.

The mouse is recognised by Apple's device ID, not by its name. Over Bluetooth it often carries the name it was
given on a Mac or iPad.

## Installing

    ./maak-deb.sh
    sudo apt install ./uit/magicmouse-linux_1.4.0_all.deb

**Magic Mouse settings** then appears in the menu. The package includes a udev rule that lets you change the
scroll settings of the driver (`hid_magicmouse`) without administrator rights.

Requires Python 3, GTK 3, `xinput` and `bluez`. The panel icon also needs `gir1.2-xapp-1.0` (installed by default
on Linux Mint).

## Separate window or in System Settings

The settings are always in the menu as **Magic Mouse settings**. If you use Cinnamon, you can also have them added to
your computer's System Settings. The **Show in System Settings** checkbox at the bottom of the window controls this:

- **On** (default): "Magic Mouse" gets its own page under Hardware.
- **Off**: only the separate window.

Then reopen System Settings. The choice is per user and does not change how the mouse works.

This is meant for Linux Mint, LMDE, Debian and Ubuntu with Cinnamon, and was tested on Linux Mint 22. On other desktops,
such as GNOME, KDE, Xfce and MATE, the checkbox is not there and you use the separate window.

## Tips

- **With the cable plugged in** a Magic Mouse 2 is tilted: the port is on the bottom. Use it wirelessly.
- **The mouse keeps disconnecting** and does not move? It has frozen. Switch it off underneath, wait 10 seconds and
  switch it on again; restarting the computer does not help. The program shows a notification when this happens.
- **Pairing fails** (`AuthenticationCanceled`)? The mouse is still paired with a Mac or iPad. Turn Bluetooth off
  there, switch the mouse off and on again, and click **Pair**.
- X11 only. On Wayland the compositor configures the mouse, not `xinput`.

## Checking

    ./controleer.sh pakket

## Also by 3dhype

- [intuos4-linux](https://github.com/3dhype/intuos4-linux/blob/main/README.en.md): keys, ring and displays of the Wacom Intuos4
- [airpods-linux](https://github.com/3dhype/airpods-linux/blob/main/README.en.md): battery, noise control and pausing for Apple AirPods

## Licence

GPL-3.0 or later. Not made or endorsed by Apple.
