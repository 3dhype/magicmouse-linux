# magicmouse-linux

Instelvenster voor de Apple Magic Mouse op Linux (X11, getest met Cinnamon).

- **Aanwijzer:** snelheid, versnelling (oplopend of gelijkmatig), linkshandig.
- **Scrollen:** scrollen met de vinger aan/uit, scrollsnelheid, sneller scrollen bij doorvegen, natuurlijk en zijwaarts scrollen.
- **Knoppen:** tik in het midden als middelklik.
- **Bluetooth:** zoeken, koppelen, verbinden, loskoppelen en vergeten.
- Een tekening van de muis met genummerde vlakken, de accustand (ook als muisje in het paneel), en een vak om klikken en scrollen uit te proberen.

Wijzigingen werken meteen en worden bewaard in `~/.config/magicmouse-linux/instellingen.json`.
Bij het inloggen en telkens als de muis verbindt, zet `magicmouse-achtergrond` ze opnieuw.

## Installeren

    ./maak-deb.sh
    sudo apt install ./uit/magicmouse-linux_1.2.0_all.deb

Het pakket bevat een udev-regel waarmee je de scrollinstellingen van het stuurprogramma
(`hid_magicmouse`) zonder beheerrechten kunt aanpassen.

## Controleren

    ./controleer.sh pakket
