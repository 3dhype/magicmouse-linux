# SPDX-License-Identifier: GPL-3.0-or-later
"""Accu-icoontjes tekenen: een liggende accu voor het venster en een muisje voor het paneel."""
import math, os

GROEN, ORANJE, ROOD = (.36, .75, .38), (.95, .62, .2), (.9, .3, .27)


def kleur(lading):
    return GROEN if lading > 50 else ORANJE if lading > 20 else ROOD


def rond(cr, x, y, b, h, r):
    cr.new_sub_path()
    for mx, my, a in ((x + b - r, y + r, -1), (x + b - r, y + h - r, 0), (x + r, y + h - r, 1), (x + r, y + r, 2)):
        cr.arc(mx, my, r, a * math.pi / 2, (a + 1) * math.pi / 2)
    cr.close_path()


def bliksem(cr, mx, my, g):
    """Bliksemschicht met midden (mx, my), g is de hoogte."""
    punten = [(.15, -.5), (-.3, .08), (0, .08), (-.15, .5), (.3, -.08), (0, -.08)]
    cr.move_to(mx + punten[0][0] * g, my + punten[0][1] * g)
    for px, py in punten[1:]:
        cr.line_to(mx + px * g, my + py * g)
    cr.close_path()


def teken_liggend(cr, x, y, b, h, lading, laadt, rand=(.75, .75, .78)):
    """Liggende accu zoals in een telefoon, met een nopje rechts."""
    cr.set_line_width(1.5)
    rond(cr, x + .75, y + .75, b - 4.5, h - 1.5, 3)
    cr.set_source_rgb(*rand)
    cr.stroke()
    cr.rectangle(x + b - 3, y + h * .3, 3, h * .4)
    cr.fill()
    vol = (b - 9) * max(0, min(100, lading)) / 100
    if vol > 0:
        rond(cr, x + 3, y + 3, max(vol, 2.5), h - 6, 1.5)
        cr.set_source_rgb(*kleur(lading))
        cr.fill()
    if laadt:
        bliksem(cr, x + (b - 3) / 2, y + h / 2, h * .8)
        cr.set_source_rgb(1, 1, 1)
        cr.fill_preserve()
        cr.set_source_rgb(.2, .2, .2)
        cr.set_line_width(.8)
        cr.stroke()


def teken_muis(cr, g, lading, laadt):
    """Muisje van g bij g beeldpunten dat van onder volloopt, voor in het paneel."""
    b, h = g * .56, g * .9
    x, y = (g - b) / 2, (g - h) / 2
    lw = max(1.5, g / 14)
    # vulling, afgekapt op de vorm van de muis
    cr.save()
    rond(cr, x + lw, y + lw, b - 2 * lw, h - 2 * lw, (b - 2 * lw) / 2)
    cr.clip()
    vol = (h - 2 * lw) * max(0, min(100, lading)) / 100
    cr.rectangle(x, y + h - lw - vol, b, vol)
    cr.set_source_rgb(*kleur(lading))
    cr.fill()
    cr.restore()
    # omtrek met een donkere rand eromheen, zodat hij op licht en donker paneel te zien is
    for breedte, k in ((lw + 1.5, (0, 0, 0, .55)), (lw, (1, 1, 1, 1))):
        rond(cr, x + lw / 2, y + lw / 2, b - lw, h - lw, (b - lw) / 2)
        cr.set_source_rgba(*k)
        cr.set_line_width(breedte)
        cr.stroke()
    # naad tussen linker- en rechterknop, zodat het als muis herkenbaar is
    if not laadt:
        cr.move_to(g / 2, y + lw)
        cr.line_to(g / 2, y + h * .32)
        cr.set_source_rgba(1, 1, 1, .9)
        cr.set_line_width(max(1, lw * .7))
        cr.stroke()
    if laadt:
        bliksem(cr, g / 2, g / 2, h * .55)
        cr.set_source_rgb(1, 1, 1)
        cr.fill_preserve()
        cr.set_source_rgba(0, 0, 0, .7)
        cr.set_line_width(max(1, g / 24))
        cr.stroke()


def paneelplaatje(lading, laadt, map_, grootte=48):
    """Schrijft het muisje als PNG (één per stand van 5 procent) en geeft het pad terug."""
    import cairo
    stap = int(round(lading / 5.0) * 5)
    pad = os.path.join(map_, 'accu-%d%s.png' % (stap, '-laadt' if laadt else ''))
    if not os.path.exists(pad):
        os.makedirs(map_, exist_ok=True)
        vlak = cairo.ImageSurface(cairo.FORMAT_ARGB32, grootte, grootte)
        teken_muis(cairo.Context(vlak), grootte, stap, laadt)
        vlak.write_to_png(pad + '.nieuw')
        os.replace(pad + '.nieuw', pad)
    return pad
