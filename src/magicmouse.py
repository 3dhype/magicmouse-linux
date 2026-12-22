#!/usr/bin/python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Instellingen van de Apple Magic Mouse op Linux (X11) bewaren en toepassen.

Twee soorten instellingen:
- aanwijzer (libinput via xinput): snelheid, versnelling, natuurlijk scrollen, linkshandig, zijwaarts scrollen;
- stuurprogramma (hid_magicmouse in /sys/module): scrollsnelheid, scrollversnelling, middelste knop,
  scrollen met de vinger. Het pakket maakt die met een udev-regel schrijfbaar.

Met --achtergrond blijft het programma draaien en past het de instellingen opnieuw toe als de muis
(opnieuw) verbonden wordt of als Cinnamon zijn eigen muisinstellingen weer over alle muizen legt.
"""
import glob, json, os, subprocess, sys, time

NAAM = 'Magic Mouse'
MAP = os.path.join(os.environ.get('XDG_CONFIG_HOME') or os.path.expanduser('~/.config'), 'magicmouse-linux')
BESTAND = os.path.join(MAP, 'instellingen.json')
SYSTEEM = '/usr/share/cinnamon/cinnamon-settings/cinnamon-settings.py'     # Systeeminstellingen van Cinnamon
PARAMS = '/sys/module/hid_magicmouse/parameters'

STANDAARD = {
    # aanwijzer
    'snelheid': 0.0,            # -1 (traag) tot 1 (snel)
    'versnelling': True,        # True: oplopend (adaptive), False: gelijkmatig (flat)
    'natuurlijk': False,        # scrollen zoals op de Mac
    'linkshandig': False,
    'zijwaarts': True,          # zijwaarts scrollen
    # stuurprogramma
    'scrollsnelheid': 32,       # 0 tot 63
    'scrollversnelling': False,
    'middelknop': True,         # tik in het midden is middelklik
    'scrollwiel': True,         # vegen met de vinger is scrollen
    # programma
    'systeem': True,            # ook als pagina in Systeeminstellingen van Cinnamon
}
STUUR = {'scrollsnelheid': 'scroll_speed', 'scrollversnelling': 'scroll_acceleration',
         'middelknop': 'emulate_3button', 'scrollwiel': 'emulate_scroll_wheel'}


# ---------------------------------------------------------------- bewaren
def lees(bestand=None):
    """Bewaarde instellingen, aangevuld met de standaard; onbekende of foute waarden vallen terug."""
    s = dict(STANDAARD)
    try:
        with open(bestand or BESTAND) as f:
            data = json.load(f)
    except (OSError, ValueError):
        return s
    if not isinstance(data, dict):
        return s
    for k, v in data.items():
        if k in s and type(v) is type(s[k]) or (k == 'snelheid' and type(v) is int):
            s[k] = v
    s['snelheid'] = min(1.0, max(-1.0, float(s['snelheid'])))
    s['scrollsnelheid'] = min(63, max(0, s['scrollsnelheid']))
    return s


def bewaar(s, bestand=None):
    bestand = bestand or BESTAND
    os.makedirs(os.path.dirname(bestand), exist_ok=True)
    tijdelijk = bestand + '.nieuw'
    with open(tijdelijk, 'w') as f:
        json.dump({k: s[k] for k in STANDAARD}, f, indent=1)
    os.replace(tijdelijk, bestand)


# ---------------------------------------------------------------- aanwijzer (xinput)
# Apple meldt zich via USB als 05AC en via Bluetooth als 004C; producten: Magic Mouse 1, 2 en USB-C
APPLE = (0x05AC, 0x004C)
PRODUCT_IDS = (0x030D, 0x0269, 0x0323)


def is_magic_id(tekst):
    """Waarde van 'Device Product ID' uit xinput, zoals '76, 617'."""
    try:
        leverancier, product = (int(x) for x in tekst.split(','))
    except ValueError:
        return False
    return leverancier in APPLE and product in PRODUCT_IDS


def muizen():
    """xinput-nummers van alle Magic Mouse-aanwijzers (via USB zijn het er twee).

    Op naam zoeken werkt niet: via Bluetooth heet de muis zoals hij op een Mac of iPad genoemd is."""
    try:
        uit = subprocess.run(['xinput', 'list', '--short'], capture_output=True, text=True, timeout=5).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    ids = []
    for regel in uit.splitlines():
        if 'slave  pointer' not in regel or 'id=' not in regel:
            continue
        nummer = regel.split('id=')[1].split()[0]
        try:
            props = subprocess.run(['xinput', 'list-props', nummer], capture_output=True, text=True,
                                   timeout=5).stdout
        except (OSError, subprocess.SubprocessError):
            continue
        for p in props.splitlines():
            if 'Device Product ID (' in p and is_magic_id(p.split(':', 1)[1]):
                ids.append(nummer)
    return ids


def profiel(aantal, oplopend):
    """Waarden voor 'libinput Accel Profile Enabled': adaptive, flat (en soms custom)."""
    w = ['0'] * max(2, aantal)
    w[0 if oplopend else 1] = '1'
    return w


def aanwijzer_opdrachten(nummer, s, profielen=2):
    zet = lambda prop, *w: ['xinput', 'set-prop', nummer, prop, *[str(x) for x in w]]
    b = lambda x: 1 if x else 0
    return [zet('libinput Accel Speed', '%.2f' % s['snelheid']),
            zet('libinput Accel Profile Enabled', *profiel(profielen, s['versnelling'])),
            zet('libinput Natural Scrolling Enabled', b(s['natuurlijk'])),
            zet('libinput Left Handed Enabled', b(s['linkshandig'])),
            zet('libinput Horizontal Scroll Enabled', b(s['zijwaarts']))]


def aantal_profielen(nummer):
    try:
        uit = subprocess.run(['xinput', 'list-props', nummer], capture_output=True, text=True, timeout=5).stdout
    except (OSError, subprocess.SubprocessError):
        return 2
    for regel in uit.splitlines():
        if 'libinput Accel Profile Enabled (' in regel:
            return len(regel.split(':', 1)[1].split(','))
    return 2


def pas_aanwijzer_toe(s):
    """Geeft het aantal gevonden muizen terug."""
    ids = muizen()
    for nummer in ids:
        for opdracht in aanwijzer_opdrachten(nummer, s, aantal_profielen(nummer)):
            subprocess.run(opdracht, capture_output=True, timeout=5)
    return len(ids)


# ---------------------------------------------------------------- stuurprogramma (sysfs)
def stuur_beschikbaar(params=PARAMS):
    return os.path.isdir(params)


def stuur_schrijfbaar(params=PARAMS):
    return all(os.access(os.path.join(params, p), os.W_OK) for p in STUUR.values())


def pas_stuur_toe(s, params=PARAMS):
    """Schrijft de waarden van het stuurprogramma; geeft False als dat niet mocht."""
    gelukt = True
    for sleutel, param in STUUR.items():
        v = s[sleutel]
        tekst = str(v) if type(v) is int else ('Y' if v else 'N')
        try:
            with open(os.path.join(params, param), 'w') as f:
                f.write(tekst)
        except OSError:
            gelukt = False
    return gelukt


def accu():
    """Lading in procenten en of hij laadt, of None als de muis geen accu doorgeeft."""
    for d in glob.glob('/sys/class/power_supply/*'):
        if os.path.basename(os.path.realpath(os.path.join(d, 'device', 'driver'))) != 'magicmouse':
            continue
        try:
            with open(os.path.join(d, 'capacity')) as f:
                lading = int(f.read())
            with open(os.path.join(d, 'status')) as f:
                laadt = f.read().strip() == 'Charging'
            return lading, laadt
        except (OSError, ValueError):
            continue
    return None


# ---------------------------------------------------------------- Bluetooth (bluetoothctl)
# Apple (004C) met het product van een Magic Mouse: 1, 2 en de versie met USB-C
PRODUCTEN = ('030D', '0269', '0323')


def bt(*opdracht, invoer=None, tijd=10):
    try:
        r = subprocess.run(['bluetoothctl', *opdracht], input=invoer, capture_output=True, text=True, timeout=tijd)
        return r.stdout
    except (OSError, subprocess.SubprocessError):
        return ''


def bt_info(mac, tekst=None):
    """Naam, gekoppeld, verbonden en vertrouwd van één apparaat."""
    info = {'mac': mac}
    for regel in (bt('info', mac) if tekst is None else tekst).splitlines():
        sleutel, _, waarde = regel.strip().partition(': ')
        if sleutel in ('Name', 'Modalias', 'Icon'):
            info[sleutel.lower()] = waarde
        elif sleutel in ('Paired', 'Connected', 'Trusted'):
            info[sleutel.lower()] = waarde == 'yes'
    return info


def is_magic(info):
    m = info.get('modalias', '').upper()
    return m.startswith('BLUETOOTH:V004CP') and m[16:20] in PRODUCTEN


def bt_klaar():
    """True als er een Bluetooth-ontvanger is die aan staat."""
    tekst = bt('show')
    return 'Controller' in tekst and 'Powered: yes' in tekst


def bt_muizen():
    """Alle bekende Magic Mouse-apparaten met hun toestand."""
    uit = []
    for regel in bt('devices').splitlines():
        delen = regel.split()
        if len(delen) >= 2 and delen[0] == 'Device':
            info = bt_info(delen[1])
            if is_magic(info):
                uit.append(info)
    return uit


def bt_zoek(seconden=12):
    bt('--timeout', str(seconden), 'scan', 'on', tijd=seconden + 5)
    return bt_muizen()


def bt_koppel(mac):
    """Koppelen met een koppelhulp, dan vertrouwen en verbinden. Geeft (gelukt, melding)."""
    invoer = 'agent NoInputNoOutput\ndefault-agent\npair %s\n' % mac
    p = subprocess.Popen(['bluetoothctl'], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, text=True)
    try:
        p.stdin.write(invoer)
        p.stdin.flush()
        time.sleep(20)
        p.stdin.write('quit\n')
        p.stdin.flush()
        tekst = p.communicate(timeout=5)[0]
    except (OSError, subprocess.SubprocessError):
        p.kill()
        tekst = ''
    if not bt_info(mac).get('paired'):
        return False, 'AuthenticationCanceled' if 'AuthenticationCanceled' in tekst else 'mislukt'
    bt('trust', mac)
    return bt_verbind(mac)


def bt_verbind(mac):
    bt('--timeout', '15', 'connect', mac, tijd=20)
    return (bool(bt_info(mac).get('connected')), '')


def bt_verbreek(mac):
    bt('disconnect', mac)
    return (not bt_info(mac).get('connected'), '')


def bt_vergeet(mac):
    bt('remove', mac)
    return (True, '')


def pas_toe(s):
    aantal = pas_aanwijzer_toe(s)
    pas_stuur_toe(s)
    return aantal


# ---------------------------------------------------------------- vastgelopen muis
class Wegvallen:
    """Herkent een vastgelopen muis: hij verbindt wel maar zwijgt daarna, zodat Bluetooth hem na ruim
    20 seconden loslaat, en dat telkens opnieuw. Alleen de muis zelf uit en aan zetten helpt dan."""
    KORT = 40       # seconden; een verbinding die langer duurt, telt als gezond
    FLITS = 5       # korter dan dit is het wisselen van stuurprogramma bij het verbinden
    PAUZE = 60      # langer weg dan dit: de muis was gewoon uit
    AANTAL = 3

    def __init__(self):
        self.sinds = self.weg = None
        self.keer, self.gemeld = 0, False

    def verbonden(self, nu):
        if self.weg is not None and nu - self.weg > self.PAUZE:
            self.keer = 0
        self.sinds = nu

    def verbroken(self, nu):
        """Geeft True als het tijd is voor een melding; één keer per reeks."""
        duur, self.sinds, self.weg = None if self.sinds is None else nu - self.sinds, None, nu
        if duur is None or duur < self.FLITS:
            return False
        if duur > self.KORT:
            self.keer, self.gemeld = 0, False
            return False
        self.keer += 1
        if self.keer < self.AANTAL or self.gemeld:
            return False
        self.gemeld = True
        return True


def is_magic_apparaat(d):
    """Of een Gdk.Device een Magic Mouse is."""
    try:
        return int(d.get_vendor_id(), 16) in APPLE and int(d.get_product_id(), 16) in PRODUCT_IDS
    except (TypeError, ValueError):
        return False


def bewaak_wegvallen(stoel, meld, klok=time.monotonic):
    """Roept meld() aan als de muis steeds kort na het verbinden wegvalt."""
    w = Wegvallen()
    stoel.connect('device-added', lambda _, d: is_magic_apparaat(d) and w.verbonden(klok()))
    stoel.connect('device-removed', lambda _, d: is_magic_apparaat(d) and w.verbroken(klok()) and meld())


def meld_vastgelopen():
    """Bureaubladmelding die blijft staan tot je hem wegklikt. Geeft het nummer ervan, of None als het
    niet lukte. Wacht op antwoord: anders verdwijnt de verbinding voordat het bericht verstuurd is."""
    from gi.repository import Gio, GLib
    from taal import T
    try:
        return Gio.bus_get_sync(Gio.BusType.SESSION).call_sync(
            'org.freedesktop.Notifications', '/org/freedesktop/Notifications', 'org.freedesktop.Notifications',
            'Notify', GLib.Variant('(susssasa{sv}i)', (
                NAAM, 0, 'input-mouse', T('De Magic Mouse valt steeds weg'),
                T('Waarschijnlijk is de muis vastgelopen. Zet hem met het schuifje onderop uit, wacht 10 tellen '
                  'en zet hem weer aan.'), [], {'urgency': GLib.Variant('y', 2)}, 0)),
            None, Gio.DBusCallFlags.NONE, 5000, None).unpack()[0]
    except GLib.Error as fout:
        print(fout, flush=True)


# ---------------------------------------------------------------- achtergrond
def achtergrond():
    """Instellingen toepassen bij inloggen, bij het verbinden van de muis en na Cinnamons eigen muisinstellingen."""
    import gi
    gi.require_version('Gdk', '3.0')
    from gi.repository import Gdk, Gio, GLib
    Gdk.init([])
    wacht = [None]

    def later(*_):
        # even wachten: Cinnamon zet bij een nieuwe muis eerst zijn eigen waarden
        if wacht[0]:
            GLib.source_remove(wacht[0])
        wacht[0] = GLib.timeout_add(1500, nu)

    def nu():
        wacht[0] = None
        pas_toe(lees())
        return False

    stoel = Gdk.Display.get_default().get_default_seat()
    stoel.connect('device-added', later)
    bewaak_wegvallen(stoel, meld_vastgelopen)
    bewaakt = []
    for schema in ('org.cinnamon.desktop.peripherals.mouse', 'org.gnome.desktop.peripherals.mouse'):
        if Gio.SettingsSchemaSource.get_default().lookup(schema, True):
            g = Gio.Settings.new(schema)
            g.connect('changed', later)
            bewaakt.append(g)
    paneel = Paneel()
    stoel.connect('device-added', lambda *_: GLib.timeout_add(3000, paneel.vernieuw))
    stoel.connect('device-removed', lambda *_: GLib.timeout_add(1000, paneel.vernieuw))
    nu()
    GLib.MainLoop().run()


class Paneel:
    """Muisje in het paneel dat de accustand toont; een klik opent de instellingen."""
    def __init__(self):
        import gi
        try:
            gi.require_version('XApp', '1.0')
            gi.require_version('Gtk', '3.0')
            from gi.repository import XApp, Gtk, GLib
        except (ValueError, ImportError):
            self.icoon = None           # geen XApp: dan alleen het venster
            return
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from taal import T
        self.T = T
        self.icoon = XApp.StatusIcon()
        self.icoon.set_name('magicmouse-linux')
        self.icoon.connect('activate', lambda *a: self.open())
        menu = Gtk.Menu()
        item = Gtk.MenuItem(label=T('Instellingen openen'))
        item.connect('activate', lambda *_: self.open())
        menu.append(item)
        menu.show_all()
        self.icoon.set_secondary_menu(menu)
        self.vernieuw()
        GLib.timeout_add_seconds(60, self.vernieuw)

    def open(self):
        venster = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'instellingen.py')
        subprocess.Popen([sys.executable, venster], start_new_session=True)

    def vernieuw(self, *_):
        if not self.icoon:
            return False
        import accu as plaatjes
        a = accu()
        self.icoon.set_visible(a is not None)
        if a:
            cache = os.path.join(os.environ.get('XDG_CACHE_HOME') or os.path.expanduser('~/.cache'),
                                 'magicmouse-linux')
            self.icoon.set_icon_name(plaatjes.paneelplaatje(a[0], a[1], cache))
            self.icoon.set_tooltip_text((self.T('Magic Mouse: accu %d%%, laadt op') if a[1]
                                         else self.T('Magic Mouse: accu %d%%')) % a[0])
        return True


if __name__ == '__main__':
    if '--achtergrond' in sys.argv:
        achtergrond()
    else:
        print('%d muis(en) ingesteld' % pas_toe(lees()))
