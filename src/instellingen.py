#!/usr/bin/python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Instelvenster voor de Apple Magic Mouse. Wijzigingen werken meteen en worden bewaard."""
import os
os.environ.setdefault('GDK_BACKEND', 'x11')
import math, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, GLib
import magicmouse as mm
import accu, kleur
from taal import T

VOORBEELD = '\n'.join('%d. %s' % (i, T('Tekst om in te scrollen.')) + ' ·' * (i % 40) for i in range(1, 120))
LABEL = 130          # breedte van de labels voor de schuiven, zodat alles onder elkaar staat


# ---------------------------------------------------------------- tekening
def nummer(cr, n, x, y, r=9):
    """Rondje in de themakleur met een nummer, zoals in het Wacom-programma."""
    cr.new_path()
    cr.arc(x, y, r, 0, 2 * math.pi)
    cr.set_source_rgb(*kleur.bol())
    cr.fill()
    cr.set_source_rgb(1, 1, 1)
    cr.set_font_size(12)
    cr.move_to(x - 3.5, y + 4.5)
    cr.show_text(str(n))


def muisvorm(cr, x, y, b, h):
    """Bovenaanzicht van de Magic Mouse: een lang afgerond vlak, vooraan iets smaller."""
    cr.new_path()
    cr.move_to(x + b / 2, y)
    cr.curve_to(x + b * .98, y, x + b, y + h * .18, x + b, y + h * .45)
    cr.curve_to(x + b, y + h * .8, x + b * .9, y + h, x + b / 2, y + h)
    cr.curve_to(x + b * .1, y + h, x, y + h * .8, x, y + h * .45)
    cr.curve_to(x, y + h * .18, x + b * .02, y, x + b / 2, y)
    cr.close_path()


class Muistekening(Gtk.DrawingArea):
    """De Magic Mouse van boven, met genummerde vlakken; het vlak dat je indrukt licht op."""
    B, H = 120, 210

    def __init__(self, venster):
        super().__init__()
        self.v = venster
        self.ingedrukt = None
        self.set_size_request(self.B + 70, self.H + 20)
        self.connect('draw', self.teken)

    def druk(self, knop):
        self.ingedrukt = knop
        self.queue_draw()
        GLib.timeout_add(400, self.los)

    def los(self):
        self.ingedrukt = None
        self.queue_draw()
        return False

    def teken(self, _, cr):
        s = self.v.s
        x, y, b, h = 35, 10, self.B, self.H
        # schaduw en behuizing
        muisvorm(cr, x + 2, y + 3, b, h)
        cr.set_source_rgba(0, 0, 0, .35)
        cr.fill()
        muisvorm(cr, x, y, b, h)
        cr.set_source_rgb(.93, .93, .94)
        cr.fill_preserve()
        cr.set_source_rgb(.62, .62, .66)
        cr.set_line_width(1.2)
        cr.stroke()
        # licht op als je in het proefvak klikt (links en rechts wisselen bij linkshandig)
        voor = h * .42
        if self.ingedrukt in (1, 3):
            links = (self.ingedrukt == 1) != s['linkshandig']
            cr.save()
            muisvorm(cr, x, y, b, h)
            cr.clip()
            cr.rectangle(x if links else x + b / 2, y, b / 2, voor)
            cr.set_source_rgba(*kleur.lijn(), .45)
            cr.fill()
            cr.restore()
        if self.ingedrukt == 2 and s['middelknop']:
            cr.arc(x + b / 2, y + voor * .55, 16, 0, 2 * math.pi)
            cr.set_source_rgba(*kleur.lijn(), .55)
            cr.fill()
        # de naad tussen links en rechts
        cr.set_source_rgb(.72, .72, .76)
        cr.set_line_width(1)
        cr.move_to(x + b / 2, y + 6)
        cr.line_to(x + b / 2, y + voor)
        cr.stroke()
        # scrollpijlen op het aanraakvlak
        if s['scrollwiel']:
            mx, my = x + b / 2, y + h * .62
            cr.set_source_rgb(.55, .55, .6)
            cr.set_line_width(2)
            for dx, dy in ((0, -1), (0, 1)) + (((-1, 0), (1, 0)) if s['zijwaarts'] else ()):
                cr.move_to(mx + dx * 8, my + dy * 8)
                cr.line_to(mx + dx * 24, my + dy * 24)
                cr.stroke()
                px, py = mx + dx * 28, my + dy * 28
                cr.move_to(px, py)
                cr.line_to(px - dx * 7 - dy * 5, py - dy * 7 - dx * 5)
                cr.line_to(px - dx * 7 + dy * 5, py - dy * 7 + dx * 5)
                cr.close_path()
                cr.fill()
        # stip voor de middelklik
        if s['middelknop']:
            cr.arc(x + b / 2, y + voor * .62, 3.5, 0, 2 * math.pi)
            cr.set_source_rgb(*kleur.lijn())
            cr.fill()
        # nummers met lijntjes naar buiten: (nummer, punt op de muis, nummer ernaast)
        lx, rx = x - 22, x + b + 22
        punten = [(1, x + b * .25, y + voor * .35, lx, y + voor * .35),
                  (2, x + b * .75, y + voor * .35, rx, y + voor * .35)]
        if s['linkshandig']:
            punten = [(1, x + b * .75, y + voor * .35, rx, y + voor * .35),
                      (2, x + b * .25, y + voor * .35, lx, y + voor * .35)]
        if s['middelknop']:
            punten.append((3, x + b / 2 + 4, y + voor * .62, rx, y + voor * .62 + 26))
        if s['scrollwiel']:
            punten.append((4, x + b / 2 - 30, y + h * .62, lx, y + h * .62))
        for n, px, py, nx, ny in punten:
            cr.set_source_rgb(*kleur.lijn())
            cr.set_line_width(1)
            cr.move_to(px, py)
            cr.line_to(nx, ny)
            cr.stroke()
            nummer(cr, n, nx, ny)


# ---------------------------------------------------------------- venster
class Inhoud(Gtk.Box):
    """Alle instellingen in één vak: los in een venster (los=True) of als pagina in Systeeminstellingen."""
    def __init__(self, los=True):
        super().__init__()
        self.s = mm.lees()
        self.wacht = None
        self.knoppen = {}
        self.stuurrijen = []
        self.vullen = True
        self.bezig = False
        self.klokken = []

        hoofd = Gtk.Box(spacing=28)
        self.pack_start(hoofd, True, True, 0)

        # links: tekening, uitleg en Bluetooth
        links = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        links.set_size_request(250, -1)
        hoofd.pack_start(links, False, False, 0)
        self.tekening = Muistekening(self)
        self.tekening.set_halign(Gtk.Align.CENTER)
        links.pack_start(self.tekening, False, False, 0)
        # accustand: icoontje met percentage, onder de tekening
        self.accu = None
        self.accurij = Gtk.Box(spacing=8, halign=Gtk.Align.CENTER)
        self.accuplaatje = Gtk.DrawingArea()
        self.accuplaatje.set_size_request(34, 16)
        self.accuplaatje.set_valign(Gtk.Align.CENTER)
        self.accuplaatje.connect('draw', lambda _, cr: self.accu and accu.teken_liggend(cr, 0, 0, 34, 16, *self.accu))
        self.accutekst = Gtk.Label()
        self.accurij.pack_start(self.accuplaatje, False, False, 0)
        self.accurij.pack_start(self.accutekst, False, False, 0)
        self.accuplaatje.show()
        self.accutekst.show()
        self.accurij.set_no_show_all(True)     # alleen tonen als de muis een accustand doorgeeft
        links.pack_start(self.accurij, False, False, 2)
        self.uitleg = Gtk.Grid(column_spacing=8, row_spacing=4)
        links.pack_start(self.uitleg, False, False, 6)
        self.status = Gtk.Label(xalign=0)
        self.status.set_line_wrap(True)
        self.status.set_max_width_chars(34)
        links.pack_start(self.status, False, False, 0)
        links.pack_start(self.kop(T('Bluetooth')), False, False, 10)
        self.bt_tekst = Gtk.Label(xalign=0)
        self.bt_tekst.set_line_wrap(True)
        self.bt_tekst.set_max_width_chars(34)
        links.pack_start(self.bt_tekst, False, False, 0)
        self.bt_knoppen = Gtk.FlowBox(selection_mode=Gtk.SelectionMode.NONE, max_children_per_line=2,
                                      column_spacing=6, row_spacing=6, homogeneous=True)
        links.pack_start(self.bt_knoppen, False, False, 4)
        self.bt_draai = Gtk.Spinner()
        links.pack_start(self.bt_draai, False, False, 0)

        # rechts: instellingen en uitproberen
        rechts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        hoofd.pack_start(rechts, True, True, 0)
        rechts.pack_start(self.kop(T('Aanwijzer')), False, False, 0)
        rechts.pack_start(self.schuif('snelheid', T('Snelheid'), -1, 1, 0.05, 0), False, False, 0)
        rij = Gtk.Box(spacing=8)
        rij.pack_start(self.label(T('Versnelling')), False, False, 0)
        self.versnelling = Gtk.ComboBoxText()
        self.versnelling.append('ja', T('Oplopend: sneller bewegen gaat verder'))
        self.versnelling.append('nee', T('Gelijkmatig: altijd even ver'))
        self.versnelling.connect('changed', lambda w: self.zet('versnelling', w.get_active_id() == 'ja'))
        rij.pack_start(self.versnelling, True, True, 0)
        rechts.pack_start(rij, False, False, 0)
        rechts.pack_start(self.vink('linkshandig', T('Linkshandig (knoppen omgewisseld)')), False, False, 0)

        rechts.pack_start(self.kop(T('Scrollen')), False, False, 8)
        rechts.pack_start(self.vink('scrollwiel', T('Scrollen met de vinger'), stuur=True), False, False, 0)
        rechts.pack_start(self.schuif('scrollsnelheid', T('Scrollsnelheid'), 0, 63, 1, 32, stuur=True),
                          False, False, 0)
        rechts.pack_start(self.vink('scrollversnelling', T('Sneller scrollen bij doorvegen'), stuur=True),
                          False, False, 0)
        rechts.pack_start(self.vink('natuurlijk', T('Natuurlijk scrollen (zoals op de Mac)')), False, False, 0)
        rechts.pack_start(self.vink('zijwaarts', T('Zijwaarts scrollen')), False, False, 0)
        self.stuurmelding = Gtk.Label(xalign=0)
        self.stuurmelding.set_line_wrap(True)
        self.stuurmelding.set_max_width_chars(50)
        rechts.pack_start(self.stuurmelding, False, False, 0)

        rechts.pack_start(self.kop(T('Knoppen')), False, False, 8)
        rechts.pack_start(self.vink('middelknop', T('Tik in het midden is middelklik'), stuur=True), False, False, 0)

        rechts.pack_start(self.kop(T('Uitproberen')), False, False, 8)
        proef = Gtk.EventBox()
        self.proef = Gtk.Label(label=T('Klik hier of scrol in de tekst eronder.'))
        self.proef.set_size_request(-1, 44)
        proef.add(self.proef)
        proef.connect('button-press-event', self.geklikt)
        kader = Gtk.Frame()
        kader.add(proef)
        rechts.pack_start(kader, False, False, 0)
        rol = Gtk.ScrolledWindow()
        rol.set_size_request(380, 120)
        tekst = Gtk.TextView(editable=False, cursor_visible=False, wrap_mode=Gtk.WrapMode.NONE)
        tekst.get_buffer().set_text(VOORBEELD)
        rol.add(tekst)
        rechts.pack_start(rol, True, True, 0)

        onder = Gtk.Box(spacing=6)
        standaard = Gtk.Button(label=T('Standaard'))
        standaard.connect('clicked', self.standaard)
        sluit = Gtk.Button(label=T('Sluiten'))
        sluit.connect('clicked', lambda *_: self.get_toplevel().close())
        onder.pack_start(standaard, False, False, 0)
        systeem = self.vink('systeem', T('Tonen in Systeeminstellingen'))
        systeem.set_tooltip_text(T('Zet deze instellingen ook als pagina bij Apparatuur in Systeeminstellingen. '
                                   'Je ziet het verschil als je Systeeminstellingen opnieuw opent.'))
        if os.path.exists(mm.SYSTEEM):      # alleen met Cinnamon
            onder.pack_start(systeem, False, False, 8)
        if los:
            onder.pack_end(sluit, False, False, 0)
        rechts.pack_end(onder, False, False, 0)
        onder.set_margin_top(8)

        self.vul()
        # alleen bijwerken zolang het vak te zien is (in Systeeminstellingen blijft het bestaan)
        self.connect('map', self.zichtbaar)
        self.connect('unmap', self.weg)

    # ------------------------------------------------ onderdelen
    def kop(self, tekst):
        l = Gtk.Label(xalign=0)
        l.set_markup('<b>%s</b>' % GLib.markup_escape_text(tekst))
        return l

    def label(self, tekst):
        l = Gtk.Label(label=tekst, xalign=0)
        l.set_size_request(LABEL, -1)
        return l

    def vink(self, sleutel, tekst, stuur=False):
        v = Gtk.CheckButton(label=tekst)
        v.connect('toggled', lambda w: self.zet(sleutel, w.get_active()))
        self.knoppen[sleutel] = (v, stuur)
        if stuur:
            self.stuurrijen.append((sleutel, v))
        return v

    def schuif(self, sleutel, tekst, laag, hoog, stap, midden, stuur=False):
        rij = Gtk.Box(spacing=8)
        rij.pack_start(self.label(tekst), False, False, 0)
        rij.pack_start(Gtk.Label(label=T('traag')), False, False, 0)
        s = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, laag, hoog, stap)
        s.set_draw_value(False)
        s.add_mark(midden, Gtk.PositionType.BOTTOM, None)
        s.connect('value-changed', lambda w: self.zet(sleutel, round(w.get_value(), 2) if stap < 1
                                                     else int(w.get_value())))
        rij.pack_start(s, True, True, 0)
        rij.pack_start(Gtk.Label(label=T('snel')), False, False, 0)
        self.knoppen[sleutel] = (s, stuur)
        if stuur:
            self.stuurrijen.append((sleutel, rij))
        return rij

    def vul(self):
        self.vullen = True
        for sleutel, (w, _) in self.knoppen.items():
            if isinstance(w, Gtk.Scale):
                w.set_value(self.s[sleutel])
            else:
                w.set_active(self.s[sleutel])
        self.versnelling.set_active_id('ja' if self.s['versnelling'] else 'nee')
        self.vullen = False
        self.grijs()
        self.vul_uitleg()
        self.tekening.queue_draw()

    def grijs(self):
        """Stuurprogramma-instellingen alleen bruikbaar als het mag; grijs dan ook echt zichtbaar maken."""
        mag = mm.stuur_schrijfbaar()
        for sleutel, w in self.stuurrijen:
            aan = mag and (sleutel in ('scrollwiel', 'middelknop') or self.s['scrollwiel'])
            w.set_sensitive(aan)
            w.set_opacity(1 if aan else .45)
        if not mm.stuur_beschikbaar():
            self.stuurmelding.set_text(T('Het stuurprogramma hid_magicmouse is niet geladen.'))
        elif not mag:
            self.stuurmelding.set_text(T('De scrollinstellingen werken pas als het pakket geïnstalleerd is.'))
        self.stuurmelding.set_visible(not mag)
        self.stuurmelding.set_no_show_all(mag)

    def vul_uitleg(self):
        for kind in self.uitleg.get_children():
            self.uitleg.remove(kind)
        regels = [(1, T('Klik')), (2, T('Rechtsklik (menu)'))]
        if self.s['middelknop']:
            regels.append((3, T('Middelknop: tik in het midden')))
        if self.s['scrollwiel']:
            regels.append((4, T('Scrollen: veeg met één vinger')))
        for i, (n, tekst) in enumerate(regels):
            bol = Gtk.DrawingArea()
            bol.set_size_request(20, 20)
            bol.connect('draw', lambda _, cr, n=n: nummer(cr, n, 10, 10))
            self.uitleg.attach(bol, 0, i, 1, 1)
            self.uitleg.attach(Gtk.Label(label=tekst, xalign=0), 1, i, 1, 1)
        self.uitleg.show_all()

    def toon_status(self):
        regels = [T('Magic Mouse gevonden.') if mm.muizen() else T('Geen Magic Mouse gevonden.')]
        self.accu = mm.accu()
        if self.accu:
            self.accutekst.set_text((T('%d%%, laadt op') if self.accu[1] else '%d%%') % self.accu[0])
            self.accuplaatje.set_tooltip_text(T('Accu van de muis'))
            self.accurij.show()
            self.accuplaatje.queue_draw()
            if self.accu[1]:
                regels.append(T('Let op: met de kabel erin ligt de muis scheef en volgt hij slecht.'))
        else:
            self.accurij.hide()
        self.status.set_text('\n'.join(regels))
        self.grijs()
        return True

    # ------------------------------------------------ Bluetooth
    def bt_vernieuw(self):
        if not self.bezig:
            threading.Thread(target=lambda: GLib.idle_add(self.bt_toon, mm.bt_klaar(), mm.bt_muizen()),
                             daemon=True).start()
        return True

    def bt_toon(self, klaar, muizen, melding=''):
        if self.bezig:
            return False
        for kind in self.bt_knoppen.get_children():
            self.bt_knoppen.remove(kind)
        knoppen = []
        if not klaar:
            tekst = T('Geen Bluetooth-ontvanger gevonden, of Bluetooth staat uit.')
        elif not muizen:
            tekst = T('Nog geen Magic Mouse gevonden. Zet de muis uit en weer aan en klik op Zoeken.')
            knoppen = [(T('Zoeken'), self.bt_zoek, None)]
        else:
            m = muizen[0]
            naam = m.get('name') or m['mac']
            if m.get('connected'):
                tekst = T('%s is verbonden.') % naam
                knoppen = [(T('Loskoppelen'), mm.bt_verbreek, m['mac'])]
            elif m.get('paired'):
                tekst = T('%s is gekoppeld, maar niet verbonden. Klik op de muis of op Verbinden.') % naam
                knoppen = [(T('Verbinden'), mm.bt_verbind, m['mac'])]
            else:
                tekst = T('%s is gevonden, maar nog niet gekoppeld.') % naam
                knoppen = [(T('Koppelen'), mm.bt_koppel, m['mac'])]
            knoppen.append((T('Vergeten'), mm.bt_vergeet, m['mac']))
        if melding:
            tekst += '\n' + melding
        self.bt_tekst.set_text(tekst)
        for label, actie, mac in knoppen:
            k = Gtk.Button(label=label)
            k.connect('clicked', lambda _, a=actie, m=mac: self.bt_doe(a, m))
            self.bt_knoppen.add(k)
        self.bt_knoppen.show_all()
        return False

    def bt_zoek(self, _=None):
        return (True, '')

    def bt_doe(self, actie, mac):
        """Bluetooth-opdrachten duren even; doe ze buiten het venster om."""
        self.bezig = True
        self.bt_knoppen.set_sensitive(False)
        self.bt_draai.start()
        self.bt_tekst.set_text(T('Bezig…') if actie != self.bt_zoek else T('Zoeken… (ongeveer 12 seconden)'))

        def werk():
            if actie == self.bt_zoek:
                mm.bt_zoek()
                gelukt, fout = True, ''
            else:
                gelukt, fout = actie(mac)
            melding = ''
            if not gelukt:
                melding = (T('De muis weigert het koppelen. Is hij nog aan een Mac of iPad gekoppeld? Zet daar '
                             'Bluetooth uit, zet de muis uit en weer aan en probeer het opnieuw.')
                           if fout == 'AuthenticationCanceled' else T('Dat lukte niet. Probeer het nog eens.'))
            GLib.idle_add(klaar, mm.bt_klaar(), mm.bt_muizen(), melding)

        def klaar(*a):
            self.bezig = False
            self.bt_knoppen.set_sensitive(True)
            self.bt_draai.stop()
            self.bt_toon(*a)
            return False
        threading.Thread(target=werk, daemon=True).start()

    # ------------------------------------------------ gebeurtenissen
    def zet(self, sleutel, waarde):
        if self.vullen:
            return
        self.s[sleutel] = waarde
        if sleutel in ('scrollwiel', 'middelknop', 'linkshandig', 'zijwaarts'):
            self.grijs()
            self.vul_uitleg()
            self.tekening.queue_draw()
        # niet bij elke stap van een schuif opnieuw toepassen
        if self.wacht:
            GLib.source_remove(self.wacht)
        self.wacht = GLib.timeout_add(250, self.toepassen)

    def toepassen(self):
        self.wacht = None
        mm.bewaar(self.s)
        mm.pas_toe(self.s)
        return False

    def standaard(self, *_):
        self.s = dict(mm.STANDAARD)
        self.vul()
        self.toepassen()

    def geklikt(self, _, e):
        naam = {1: T('Linkerknop'), 2: T('Middelknop'), 3: T('Rechterknop')}.get(e.button, str(e.button))
        self.proef.set_text(naam)
        self.tekening.druk(e.button)
        return True

    def zichtbaar(self, *_):
        self.s = mm.lees()      # kan intussen elders veranderd zijn
        self.vul()
        self.toon_status()
        self.bt_vernieuw()
        self.klokken = [GLib.timeout_add_seconds(5, self.toon_status),
                        GLib.timeout_add_seconds(5, self.bt_vernieuw)]

    def weg(self, *_):
        for k in self.klokken:
            GLib.source_remove(k)
        self.klokken = []
        self.bewaar_nu()

    def bewaar_nu(self):
        """Een wijziging die nog op de wachttijd wacht meteen bewaren."""
        if self.wacht:
            GLib.source_remove(self.wacht)
            self.toepassen()


class Venster(Gtk.Window):
    def __init__(self):
        super().__init__(title=T('Magic Mouse-instellingen'))
        self.set_icon_name('input-mouse')
        self.set_border_width(18)
        self.set_resizable(False)
        self.inhoud = Inhoud()
        self.add(self.inhoud)
        self.connect('destroy', self.dicht)

    def dicht(self, *_):
        self.inhoud.bewaar_nu()
        Gtk.main_quit()


if __name__ == '__main__':
    GLib.set_prgname('magicmouse-instellingen')
    Venster().show_all()
    Gtk.main()
