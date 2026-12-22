#!/usr/bin/python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Pagina "Magic Mouse" in Systeeminstellingen van Cinnamon (onder Hardware).

Systeeminstellingen laadt alle cs_*.py in één programma. Een fout bij het importeren
laat het hele programma vallen, dus hier mag bij het importeren niets misgaan: alles
wat kan mislukken staat in Module, waar Cinnamon fouten zelf opvangt en dan alleen
deze pagina overslaat.
"""
import importlib
import json
import os
import sys

MAP = '/usr/share/magicmouse-linux'
BESTAND = os.path.join(os.environ.get('XDG_CONFIG_HOME') or os.path.expanduser('~/.config'),
                       'magicmouse-linux', 'instellingen.json')


def laad(naam):
    """Importeert een bestand uit MAP zonder sys.path of sys.modules achter te laten.
    Andere modules (zoals die van intuos4-linux) hebben bestanden met dezelfde namen."""
    voor = set(sys.modules)
    sys.path.insert(0, MAP)
    try:
        return importlib.import_module(naam)
    finally:
        sys.path[:] = [p for p in sys.path if p != MAP]
        for n in set(sys.modules) - voor:
            if (getattr(sys.modules[n], '__file__', None) or '').startswith(MAP + '/'):
                del sys.modules[n]


class Module:
    name = 'magicmouse'
    category = 'hardware'

    def __init__(self, content_box):
        from SettingsWidgets import SidePage
        T = laad('taal').T
        self.comment = T('Snelheid, scrollen en Bluetooth van de Apple Magic Mouse')
        self.sidePage = SidePage('Magic Mouse', 'input-mouse',
                                 T('magic mouse, apple, muis, scrollen, bluetooth, accu'), content_box, module=self)

    def _loadCheck(self):
        """Cinnamon toont de pagina alleen als dit True geeft: de keuze "Tonen in Systeeminstellingen"."""
        try:
            with open(BESTAND) as f:
                return json.load(f).get('systeem') is not False
        except (OSError, ValueError, AttributeError):
            return True

    def on_module_selected(self):
        if self.loaded:
            return
        from gi.repository import Gtk
        inhoud = laad('instellingen').Inhoud(los=False)
        inhoud.set_halign(Gtk.Align.CENTER)
        inhoud.set_margin_top(18)
        inhoud.set_margin_bottom(18)
        inhoud.set_margin_start(18)
        inhoud.set_margin_end(18)
        rol = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER)
        rol.add(inhoud)
        rol.expand = True       # Systeeminstellingen laat het dan de hele pagina vullen
        self.sidePage.add_widget(rol)
