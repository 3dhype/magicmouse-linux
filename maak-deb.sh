#!/bin/sh
# Bouwt magicmouse-linux_<versie>_all.deb in de map uit/
set -eu
VERSIE=1.5.0     # ook bijwerken: pakket/changelog en CHANGELOG.md
BEHEERDER='3dhype <noreply@example.invalid>'
cd "$(dirname "$0")"
D=$(mktemp -d); trap 'rm -rf "$D"' EXIT
chmod 755 "$D"
L=$D/usr/share/magicmouse-linux
install -Dm755 -t "$L" src/magicmouse.py src/instellingen.py
install -Dm644 -t "$L" src/taal.py src/kleur.py src/accu.py
install -d "$D/usr/bin" "$D/DEBIAN"
printf '#!/bin/sh\nexec /usr/bin/python3 /usr/share/magicmouse-linux/magicmouse.py --achtergrond "$@"\n' > "$D/usr/bin/magicmouse-achtergrond"
printf '#!/bin/sh\nexec /usr/bin/python3 /usr/share/magicmouse-linux/instellingen.py "$@"\n' > "$D/usr/bin/magicmouse-instellingen"
chmod 755 "$D"/usr/bin/*
install -Dm644 pakket/71-magicmouse-linux.rules "$D/usr/lib/udev/rules.d/71-magicmouse-linux.rules"
install -Dm644 pakket/magicmouse-linux-autostart.desktop "$D/etc/xdg/autostart/magicmouse-linux.desktop"
install -Dm644 pakket/magicmouse-instellingen.desktop "$D/usr/share/applications/magicmouse-instellingen.desktop"
install -Dm644 pakket/cs_magicmouse.py "$D/usr/share/cinnamon/cinnamon-settings/modules/cs_magicmouse.py"
install -Dm644 pakket/copyright "$D/usr/share/doc/magicmouse-linux/copyright"
gzip -9nc pakket/changelog > "$D/usr/share/doc/magicmouse-linux/changelog.gz"
chmod 644 "$D/usr/share/doc/magicmouse-linux/changelog.gz"
echo /etc/xdg/autostart/magicmouse-linux.desktop > "$D/DEBIAN/conffiles"
cat > "$D/DEBIAN/control" <<C
Package: magicmouse-linux
Version: $VERSIE
Architecture: all
Maintainer: $BEHEERDER
Installed-Size: $(du -sk "$D/usr" | cut -f1)
Depends: python3 (>= 3.8), python3-gi, python3-gi-cairo, gir1.2-gtk-3.0, xinput, bluez, udev
Recommends: gir1.2-xapp-1.0
Section: utils
Priority: optional
Description: settings window for the Apple Magic Mouse
 A small settings window in English and Dutch for the Apple Magic Mouse on
 Linux (X11): pointer speed and acceleration, scroll speed, natural and
 horizontal scrolling, the emulated middle button and left-handed use.
 It shows the mouse with numbered areas and its battery level, also in
 the panel, and can pair and connect it over
 Bluetooth. The settings are applied again at login and whenever the mouse
 connects.
 Not made or endorsed by Apple.
C
cat > "$D/DEBIAN/postinst" <<'C'
#!/bin/sh
set -e
if [ "$1" = configure ] && command -v udevadm >/dev/null; then
    udevadm control --reload || true
    # udevadm trigger slaat /sys/module over; daarom de gebeurtenis zelf opnieuw laten afgaan
    [ -w /sys/module/hid_magicmouse/uevent ] && echo add > /sys/module/hid_magicmouse/uevent || true
fi
C
cat > "$D/DEBIAN/postrm" <<'C'
#!/bin/sh
set -e
if command -v udevadm >/dev/null; then
    udevadm control --reload || true
fi
C
chmod 755 "$D/DEBIAN/postinst" "$D/DEBIAN/postrm"
mkdir -p uit
dpkg-deb --root-owner-group -b "$D" "uit/magicmouse-linux_${VERSIE}_all.deb"
