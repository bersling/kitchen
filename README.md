# Küche, kurz & knackig

https://bersling.github.io/kitchen/

Kurze Anleitungen für vier Küchengeräte von Electrolux: Mikrowelle EB4L90SP, Geschirrspüler GA60KV,
Backofen EB6L50DSP und Kochfeld GK58IO mit Schaltkasten ESSL4ISP.

## Bauen

```
python3 build.py        # schreibt die Seite nach public/
open public/index.html
```

Braucht nur Python 3. Die Seite lädt nichts von fremden Servern.

## Aufbau

- `pages/*.html`: die Texte, eine Datei pro Gerät. Oben Name, Modell, PDF-Link und Einleitung, dann nach `===`
  der Kurzablauf, dann nach `===` die Abschnitte. `{{level}}`, `{{sym:salz}}` usw. setzen eine Zeichnung ein.
- `draw.py`: die Zeichnungen (SVG).
- `build.py`: setzt alles zusammen.
- `static/`: Stylesheet und Schriften.
- `publish.sh`: baut und veröffentlicht auf GitHub Pages (Branch `gh-pages`).

## Quellen

Zusammengefasst aus den offiziellen Benutzerinformationen, die auf jeder Seite verlinkt sind. Die PDFs selbst
gehören Electrolux und liegen nicht in diesem Repo. Dies ist kein Projekt von Electrolux.

In der Anleitung des Backofens steht bei VarioGuide eine Tabelle für die Mikrowelle (mit Drehscheibe und
Mikrowellendeckel). Sie ist deshalb nicht übernommen.

Schriften: Rubik Doodle Shadow, Cabin Sketch, Literata und Virgil, alle unter der SIL Open Font License 1.1
(`static/fonts/licenses/`).
