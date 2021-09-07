## Pipeflow

![alt text](img/screenshot-01.png "pipeflow")

# Was ist das?

Dieses Programm ermöglicht das Berechnen von Druckverlusten von Luftströmung in Rohrnetzen. Mit einem grafischem Editor kann ein Netzwerk aus verschiedenen Komponenten mit bestimmen Eigenschaften zusammengesetzt werden. Über den Massenerhaltungssatz und verschiedene Reibungsmodelle lassen sich die Druckverluste und die Volumenströme errechnen.

# Installation

0. Stelle sicher, dass `python` in Version `3.9` installiert ist.

1. Herunterladen des Projektes

    a. Lade die neuste Version dieses unter https://git.tu-berlin.de/hendrikberg/pipeflow/-/archive/master/pipeflow-master.zip herunter und entpacke sie.

    b. Oder klone das Repository mit  `git clone https://git.tu-berlin.de/hendrikberg/pipeflow`.

2. Installiere die notwendigen Python-Module über die Konsole

    a. macOS/Linux: `python3 -m pip install -r pipeflow/requirements.txt`

    b. Windows: `py -m install -r pipeflow\requirements.txt`

3. Ausführen `python3 pipeflow/main.py` bzw. `py pipeflow/main.py` oder via Doppelklick auf main.py aus dem Dateimanager

Bei Bildschirmen mit hoher Pixeldichte kann der Umgebungsvariable 'SCALING' die Benutzeroberfläche skaliert werden. z.B. `SCALING=2 python3 pipeflow/main.py`

# Bedienungsanleitung

Netzwerkkomponenten können aus der Symbolleiste per "Drag and Drop" auf die Arbeitsfläche bewegt werden. Die Ansicht der Arbeitsfläche und die einzelnen Komponenten lassen sich mit der linken Maustaste bewegen. Über das Mausrad kann die Ansicht vergrößert und verkleinert werden. Wird eine Komponente selektiert, so werden auf der rechten Seite die Eigenschaften der Komponente angezeigt. Die Werte sind in SI-Einheiten. Diese können hier auch editiert werden. Mit der Entfernentaste werden ein oder mehrere Komponenten gelöscht. Über die roten Knoten können Komponenten miteinander verbunden werden. Die Verbindung wird über eine Linie schematisch dargestellt. Über Datei>Add Component from File, können konfigurierte Komponenten auf dem Dateisystem zum Netzwerk hinzugefügt werden. Beispiele sind in "example_components" zu finden.

Ist ein Netzwerk erstellt, so kann mit dem Button "Calculate" das Netzwerk berechnet werden. Die Ergebnisse sind für die jeweilige Komponente unter "Results" zu finden.

# Tastenkürzel

| Tastenkombination | Funktion |
|:---|:---|
| Strg - + | Zoom in |
| Strg - - | Zoom out |
| Strg - h | Ansicht zurücksetzen |
| Strg - a | Alles markieren |
| Entf | Auswahl löschen |
| Rücktaste | Auswahl löschen |