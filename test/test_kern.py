# SPDX-License-Identifier: GPL-3.0-or-later
"""Tests voor bewaren en het opbouwen van de instellingen. Raakt de muis zelf niet aan."""
import json, os, sys, tempfile, unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
import magicmouse as mm


class Bewaren(unittest.TestCase):
    def setUp(self):
        self.map = tempfile.TemporaryDirectory()
        self.bestand = os.path.join(self.map.name, 'sub', 'instellingen.json')

    def tearDown(self):
        self.map.cleanup()

    def test_zonder_bestand_standaard(self):
        self.assertEqual(mm.lees(self.bestand), mm.STANDAARD)

    def test_heen_en_terug(self):
        s = dict(mm.STANDAARD, snelheid=-0.4, natuurlijk=True, scrollsnelheid=50)
        mm.bewaar(s, self.bestand)
        self.assertEqual(mm.lees(self.bestand), s)

    def test_foute_waarden_vallen_terug(self):
        os.makedirs(os.path.dirname(self.bestand))
        with open(self.bestand, 'w') as f:
            json.dump({'snelheid': 7, 'scrollsnelheid': True, 'natuurlijk': 'ja', 'onbekend': 1}, f)
        s = mm.lees(self.bestand)
        self.assertEqual(s['snelheid'], 1.0)
        self.assertEqual(s['scrollsnelheid'], 32)
        self.assertFalse(s['natuurlijk'])
        self.assertNotIn('onbekend', s)

    def test_kapot_bestand(self):
        os.makedirs(os.path.dirname(self.bestand))
        with open(self.bestand, 'w') as f:
            f.write('{kapot')
        self.assertEqual(mm.lees(self.bestand), mm.STANDAARD)


class Opdrachten(unittest.TestCase):
    def test_profiel(self):
        self.assertEqual(mm.profiel(2, True), ['1', '0'])
        self.assertEqual(mm.profiel(3, False), ['0', '1', '0'])

    def test_aanwijzer(self):
        s = dict(mm.STANDAARD, snelheid=-0.25, versnelling=False, linkshandig=True)
        o = {d[3]: d[4:] for d in mm.aanwijzer_opdrachten('14', s, 3)}
        self.assertEqual(o['libinput Accel Speed'], ['-0.25'])
        self.assertEqual(o['libinput Accel Profile Enabled'], ['0', '1', '0'])
        self.assertEqual(o['libinput Left Handed Enabled'], ['1'])
        self.assertEqual(o['libinput Natural Scrolling Enabled'], ['0'])


class Stuurprogramma(unittest.TestCase):
    def test_schrijven(self):
        with tempfile.TemporaryDirectory() as d:
            for p in mm.STUUR.values():
                open(os.path.join(d, p), 'w').close()
            self.assertTrue(mm.stuur_schrijfbaar(d))
            s = dict(mm.STANDAARD, scrollsnelheid=10, middelknop=False)
            self.assertTrue(mm.pas_stuur_toe(s, d))
            lees = lambda p: open(os.path.join(d, p)).read()
            self.assertEqual(lees('scroll_speed'), '10')
            self.assertEqual(lees('emulate_3button'), 'N')
            self.assertEqual(lees('emulate_scroll_wheel'), 'Y')

    def test_niet_schrijfbaar(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertFalse(mm.pas_stuur_toe(mm.STANDAARD, os.path.join(d, 'weg')))


class Bluetooth(unittest.TestCase):
    INFO = """Device AA:BB:CC:DD:EE:FF (public)
	Name: Muis
	Icon: input-mouse
	Paired: yes
	Connected: no
	Trusted: yes
	Modalias: bluetooth:v004Cp0269d0311
"""

    def test_info(self):
        i = mm.bt_info('AA:BB:CC:DD:EE:FF', self.INFO)
        self.assertEqual(i['name'], 'Muis')
        self.assertTrue(i['paired'])
        self.assertFalse(i['connected'])
        self.assertTrue(mm.is_magic(i))

    def test_xinput_id(self):
        self.assertTrue(mm.is_magic_id(' 76, 617'))      # Bluetooth
        self.assertTrue(mm.is_magic_id('1452, 617'))     # USB
        self.assertFalse(mm.is_magic_id('1386, 186'))    # Wacom
        self.assertFalse(mm.is_magic_id('onzin'))

    def test_geen_magic_mouse(self):
        self.assertFalse(mm.is_magic({'modalias': 'bluetooth:v004Cp2002d0100'}))   # AirPods-achtig
        self.assertFalse(mm.is_magic({}))


class Wegvallen(unittest.TestCase):
    """De muis is vastgelopen als hij telkens kort na het verbinden wegvalt."""
    class Stoel:
        def __init__(self):
            self.volgers = {}

        def connect(self, sein, f):
            self.volgers[sein] = f

    class Apparaat:
        def __init__(self, v, p):
            self.get_vendor_id, self.get_product_id = lambda: v, lambda: p

    def draai(self, verbindingen, v='004c', p='0269'):
        """verbindingen: (seconden verbonden, seconden weg). Geeft na welke verbindingen er gemeld is."""
        stoel, d, nu, gemeld = self.Stoel(), self.Apparaat(v, p), [100.0], []
        mm.bewaak_wegvallen(stoel, lambda: gemeld.append(i), klok=lambda: nu[0])
        for i, (aan, weg) in enumerate(verbindingen, 1):
            stoel.volgers['device-added'](stoel, d)
            nu[0] += aan
            stoel.volgers['device-removed'](stoel, d)
            nu[0] += weg
        return gemeld

    def test_vastgelopen_geeft_een_melding(self):
        self.assertEqual(self.draai([(22.7, 5.5)] * 8), [3])

    def test_opnieuw_na_een_gezonde_verbinding(self):
        self.assertEqual(self.draai([(23, 5)] * 4 + [(3600, 5)] + [(23, 5)] * 3), [3, 8])

    def test_gewoon_gebruik_geeft_niets(self):
        self.assertEqual(self.draai([(3600, 5)] * 5), [])
        self.assertEqual(self.draai([(23, 5), (23, 5), (300, 5), (23, 5), (23, 5)]), [])
        self.assertEqual(self.draai([(23, 300)] * 5), [])       # steeds zelf uitgezet

    def test_wisselen_van_stuurprogramma_telt_niet(self):
        self.assertEqual(self.draai([(0.1, 0.1)] * 6), [])
        self.assertEqual(self.draai([(0.1, 0.1), (23, 5)] * 3), [6])

    def test_andere_apparaten_tellen_niet(self):
        self.assertEqual(self.draai([(23, 5)] * 5, v='056a', p='00ba'), [])
        self.assertEqual(self.draai([(23, 5)] * 5, v=None, p=None), [])


@unittest.skipUnless(os.environ.get('DISPLAY'), 'geen scherm')
class Systeeminstellingen(unittest.TestCase):
    def test_vinkje_bepaalt_of_cinnamon_de_pagina_toont(self):
        import importlib.util
        import instellingen
        pad = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pakket', 'cs_magicmouse.py')
        spec = importlib.util.spec_from_file_location('cs_magicmouse', pad)
        cs = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cs)
        self.assertEqual(cs.BESTAND, mm.BESTAND)
        with tempfile.TemporaryDirectory() as d:
            cs.BESTAND = os.path.join(d, 'instellingen.json')
            toont = lambda: cs.Module._loadCheck(None)
            with mock.patch.object(mm, 'BESTAND', cs.BESTAND), mock.patch.object(mm, 'pas_toe'):
                w = instellingen.Inhoud()
                self.addCleanup(w.destroy)
                vink = w.knoppen['systeem'][0]
                self.assertTrue(vink.get_active() and toont())
                for aan in (False, True):
                    vink.set_active(aan)
                    w.bewaar_nu()
                    self.assertEqual(toont(), aan)
                    self.assertEqual(mm.lees()['systeem'], aan)
            with open(cs.BESTAND, 'w') as f:
                f.write('{kapot')
            self.assertTrue(toont())


class Accu(unittest.TestCase):
    def test_kleur(self):
        import accu
        self.assertEqual(accu.kleur(80), accu.GROEN)
        self.assertEqual(accu.kleur(30), accu.ORANJE)
        self.assertEqual(accu.kleur(10), accu.ROOD)

    def test_paneelplaatje(self):
        import accu
        with tempfile.TemporaryDirectory() as d:
            pad = accu.paneelplaatje(83, False, d)
            self.assertTrue(pad.endswith('accu-85.png'))
            self.assertEqual(open(pad, 'rb').read(8), b'\x89PNG\r\n\x1a\n')
            self.assertTrue(accu.paneelplaatje(60, True, d).endswith('accu-60-laadt.png'))


class Themakleur(unittest.TestCase):
    def test_tint_houdt_de_kleur(self):
        import colorsys, kleur
        for k in ((.21, .66, .33), (.36, .44, .73), (.95, .95, .2), (0, 0, 0), (1, 1, 1), (.5, .5, .5)):
            uit = kleur.tint(k, .38, .56)
            h, l, s = colorsys.rgb_to_hls(*uit)
            self.assertTrue(.379 <= l <= .561)
            if colorsys.rgb_to_hls(*k)[2] > .1:
                self.assertAlmostEqual(h, colorsys.rgb_to_hls(*k)[0], 3)

    def test_geen_vast_blauw_meer(self):
        map_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src')
        for naam in os.listdir(map_):
            if naam.endswith('.py') and naam != 'kleur.py':
                with open(os.path.join(map_, naam)) as f:
                    self.assertNotRegex(f.read(), r'\.45, \.62, 1|\.21, \.32, \.56|\.3, \.5, \.95|\.2, \.45, \.8')


if __name__ == '__main__':
    unittest.main()
