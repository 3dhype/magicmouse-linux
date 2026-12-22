# SPDX-License-Identifier: GPL-3.0-or-later
"""Taal van het programma: Nederlands als de computer dat is, anders Engels."""
import os

EN = {
    'Magic Mouse-instellingen': 'Magic Mouse settings',
    'De Magic Mouse valt steeds weg': 'The Magic Mouse keeps disconnecting',
    'Waarschijnlijk is de muis vastgelopen. Zet hem met het schuifje onderop uit, wacht 10 tellen en zet hem weer aan.':
        'The mouse has probably frozen. Switch it off underneath, wait 10 seconds and switch it on again.',
    'Snelheid, scrollen en Bluetooth van de Apple Magic Mouse': 'Speed, scrolling and Bluetooth for the Apple Magic Mouse',
    'magic mouse, apple, muis, scrollen, bluetooth, accu': 'magic mouse, apple, mouse, scrolling, bluetooth, battery',
    'Tonen in Systeeminstellingen': 'Show in System Settings',
    'Zet deze instellingen ook als pagina bij Apparatuur in Systeeminstellingen. '
    'Je ziet het verschil als je Systeeminstellingen opnieuw opent.':
        'Also adds these settings as a page under Hardware in System Settings. '
        'You will see the change the next time you open System Settings.',
    'Aanwijzer': 'Pointer', 'Snelheid': 'Speed', 'traag': 'slow', 'snel': 'fast',
    'Versnelling': 'Acceleration',
    'Oplopend: sneller bewegen gaat verder': 'Adaptive: faster movement goes further',
    'Gelijkmatig: altijd even ver': 'Flat: always the same distance',
    'Linkshandig (knoppen omgewisseld)': 'Left-handed (buttons swapped)',
    'Scrollen': 'Scrolling', 'Scrollen met de vinger': 'Scroll with your finger',
    'Scrollsnelheid': 'Scroll speed',
    'Sneller scrollen bij doorvegen': 'Faster scrolling when you keep swiping',
    'Natuurlijk scrollen (zoals op de Mac)': 'Natural scrolling (like on a Mac)',
    'Zijwaarts scrollen': 'Horizontal scrolling',
    'Knoppen': 'Buttons', 'Tik in het midden is middelklik': 'Click in the middle is a middle click',
    'Uitproberen': 'Try it out',
    'Klik hier of scrol in de tekst eronder.': 'Click here or scroll the text below.',
    'Linkerknop': 'Left button', 'Middelknop': 'Middle button', 'Rechterknop': 'Right button',
    'Standaard': 'Defaults', 'Sluiten': 'Close',
    'Geen Magic Mouse gevonden.': 'No Magic Mouse found.',
    'Magic Mouse gevonden.': 'Magic Mouse found.',
    'Accu %d%%': 'Battery %d%%', 'Accu %d%%, laadt op': 'Battery %d%%, charging',
    'Let op: met de kabel erin ligt de muis scheef en volgt hij slecht.':
        'Note: with the cable plugged in the mouse is tilted and tracks poorly.',
    'De scrollinstellingen werken pas als het pakket geïnstalleerd is.':
        'The scroll settings only work once the package is installed.',
    'Het stuurprogramma hid_magicmouse is niet geladen.': 'The hid_magicmouse driver is not loaded.',
    'Tekst om in te scrollen.': 'Text to scroll in.',
    '%d%%, laadt op': '%d%%, charging', 'Accu van de muis': 'Mouse battery',
    'Magic Mouse: accu %d%%': 'Magic Mouse: battery %d%%',
    'Magic Mouse: accu %d%%, laadt op': 'Magic Mouse: battery %d%%, charging',
    'Instellingen openen': 'Open settings',
    'Klik': 'Click', 'Rechtsklik (menu)': 'Right click (menu)',
    'Middelknop: tik in het midden': 'Middle button: click in the middle',
    'Scrollen: veeg met één vinger': 'Scroll: swipe with one finger',
    'Bluetooth': 'Bluetooth', 'Zoeken': 'Search', 'Koppelen': 'Pair', 'Verbinden': 'Connect',
    'Loskoppelen': 'Disconnect', 'Vergeten': 'Forget', 'Bezig…': 'Working…',
    'Zoeken… (ongeveer 12 seconden)': 'Searching… (about 12 seconds)',
    'Geen Bluetooth-ontvanger gevonden, of Bluetooth staat uit.': 'No Bluetooth adapter found, or Bluetooth is off.',
    'Nog geen Magic Mouse gevonden. Zet de muis uit en weer aan en klik op Zoeken.':
        'No Magic Mouse found yet. Switch the mouse off and on again and click Search.',
    '%s is verbonden.': '%s is connected.',
    '%s is gekoppeld, maar niet verbonden. Klik op de muis of op Verbinden.':
        '%s is paired but not connected. Click the mouse or Connect.',
    '%s is gevonden, maar nog niet gekoppeld.': '%s was found but is not paired yet.',
    'De muis weigert het koppelen. Is hij nog aan een Mac of iPad gekoppeld? Zet daar Bluetooth uit, zet de muis uit en weer aan en probeer het opnieuw.':
        'The mouse refuses to pair. Is it still paired with a Mac or iPad? Turn Bluetooth off there, switch the mouse off and on again and try again.',
    'Dat lukte niet. Probeer het nog eens.': 'That did not work. Please try again.',
}


def _taal():
    for k in ('LANGUAGE', 'LC_ALL', 'LC_MESSAGES', 'LANG'):
        v = os.environ.get(k)
        if v:
            return v.split(':')[0][:2]
    return 'en'


NL = _taal() == 'nl'


def T(tekst):
    return tekst if NL else EN.get(tekst, tekst)
