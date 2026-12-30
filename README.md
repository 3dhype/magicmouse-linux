# magicmouse-linux

**Nederlands** · [English](README.en.md)

Een instelvenster voor de **Apple Magic Mouse** op Linux (X11, getest met Cinnamon op Linux Mint). Het programma is
Nederlands op Nederlandse systemen en Engels op alle andere.

![Instellingen](afbeeldingen/venster.png)

## Wat het kan

- **Aanwijzer:** snelheid, versnelling (oplopend of gelijkmatig) en linkshandig gebruik.
- **Scrollen:** scrollen met de vinger aan of uit, scrollsnelheid, sneller scrollen als je blijft vegen,
  natuurlijk scrollen (zoals op de Mac) en zijwaarts scrollen.
- **Knoppen:** een tik in het midden als middelklik.
- **Tekening van de muis** met genummerde vlakken. De tekening volgt je instellingen, en het vlak dat je indrukt
  licht op in het proefvak.
- **Bluetooth:** zoeken, koppelen, verbinden, loskoppelen en vergeten, zonder terminal.
- **Accustand** als icoontje in het venster en als muisje in het paneel. Het muisje loopt van onder vol: groen,
  oranje onder 50% en rood onder 20%, met een bliksemschicht tijdens het opladen. Een klik erop opent de instellingen.
- **Systeeminstellingen:** op Linux Mint en andere systemen met Cinnamon kies je zelf of de instellingen ook
  [in Systeeminstellingen](#los-venster-of-in-systeeminstellingen) staan.

![Muisje in het paneel](afbeeldingen/paneel.png)

Wijzigingen werken meteen en worden bewaard in `~/.config/magicmouse-linux/instellingen.json`. Bij het inloggen en
telkens als de muis verbindt, zet `magicmouse-achtergrond` ze opnieuw. Cinnamon legt anders zijn eigen muiswaarden
weer over alle muizen heen.

De muis wordt herkend aan het apparaatnummer van Apple, niet aan de naam. Via Bluetooth draagt hij vaak de naam die
hij op een Mac of iPad kreeg.

## Installeren

    ./maak-deb.sh
    sudo apt install ./uit/magicmouse-linux_1.5.0_all.deb

Daarna staat **Magic Mouse-instellingen** in het menu. Het pakket bevat een udev-regel waarmee je de
scrollinstellingen van het stuurprogramma (`hid_magicmouse`) zonder beheerrechten kunt aanpassen.

Nodig: Python 3, GTK 3, `xinput` en `bluez`. Voor het muisje in het paneel ook `gir1.2-xapp-1.0` (standaard op
Linux Mint).

## Los venster of in Systeeminstellingen

De instellingen staan altijd in het menu als **Magic Mouse-instellingen**. Gebruik je Cinnamon, dan kun je ze daarnaast
laten opnemen in de Systeeminstellingen van je computer. Je kiest dat met het vinkje **Tonen in Systeeminstellingen**
onderaan het venster:

- **Aan** (standaard): "Magic Mouse" is een eigen pagina onder Apparatuur.
- **Uit**: alleen het losse venster.

Open Systeeminstellingen daarna opnieuw. De keuze geldt per gebruiker en verandert niets aan hoe de muis werkt.

Dit is bedoeld voor Linux Mint, LMDE, Debian en Ubuntu met Cinnamon, en getest op Linux Mint 22. Op andere bureaubladen,
zoals GNOME, KDE, Xfce en MATE, is het vinkje er niet en gebruik je het losse venster.

## Tips

- **Met de kabel erin** ligt een Magic Mouse 2 scheef: de aansluiting zit aan de onderkant. Gebruik hem draadloos.
- **De muis valt steeds weg** en beweegt niet? Dan is hij vastgelopen. Zet hem onderop uit, wacht 10 tellen en zet
  hem weer aan; de computer herstarten helpt niet. Het programma geeft hier een melding van.
- **Koppelen lukt niet** (`AuthenticationCanceled`)? Dan is de muis nog aan een Mac of iPad gekoppeld. Zet daar
  Bluetooth uit, zet de muis uit en weer aan, en klik op **Koppelen**.
- Alleen X11. Onder Wayland stelt de compositor de muis in, niet `xinput`.

## Controleren

    ./controleer.sh pakket

## Ook van 3dhype

- [intuos4-linux](https://github.com/3dhype/intuos4-linux): knoppen, ring en schermpjes van de Wacom Intuos4
- [airpods-linux](https://github.com/3dhype/airpods-linux): accu, ruisonderdrukking en pauzeren voor Apple AirPods

## Licentie

GPL-3.0 of later. Niet gemaakt of goedgekeurd door Apple.
