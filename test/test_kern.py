# SPDX-License-Identifier: GPL-3.0-or-later
"""Tests voor bewaren en het opbouwen van de instellingen. Raakt de muis zelf niet aan."""
import json, os, sys, tempfile, unittest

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


if __name__ == '__main__':
    unittest.main()
