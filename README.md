## Pipeflow

![alt text](img/screenshot-01.png "pipeflow")

# Was ist das?

Dises Programm ermöglicht das Berechnen von Druckverlusten in Rohnetzen. Mit einem Grapheneditor kann ein Netzwerk aus verschiedenen Componenten bestimmen Eigenschaften zusammen gesetzt werden. Über den Massenerhaltungssatz und verschiedene Reibungsmodelle lassen sich Druckverlust und Volumenstrom bestimmen.

# Installation

1. Abhängigkeiten installieren `python3 -m pip install networkx scipy matplotlib`

2. Repositroy klonen `git clone https://git.tu-berlin.de/hendrikberg/pipeflow`

3. Ausführen `python3 pipeflow/main.py`

Bei Bildschrimen mit hoher Pixeldichte kann der Umgebungsvariable 'SCALING' die Benutzeroberfläche skaliert werden. z.B. `SCALING=2 python3 pipeflow/main.py`

# Bedienungsanleitung

Netwerkkomponenten können aus der linken Symbolleiste per Drag and Drop auf die Arbeitsfläche bewegt werden. Die Ansicht der Arbeitsfläche und die einzelenen Komponenten lassen sich mit der linken Maustaste bewegen. Über das Mausrad kann die Ansicht vergrößert und verkleinert werden. Wird eine Komponente selektiert, so werden auf der rechten Seite die Eigenschaften der Komponente angezeigt. Diese können hier auch editiert werden. Mit der Entfernentaste werden ein oder mehrere Komponenten. Über die roten Knoten können Komponenten mit einander verbunden werden. Die Verbindung wird über eine Kante schematisch dargestellt.

Ist ein Netzwerk erstellt, so kann mit dem Button "Calculate" das Netwerk berechnet werden. Die Ergebnisse sind für die jeweige Komponente unter "Results" zu finden.

# Nächste Schritte
- CIBSE Guide Datenbank integrieren
- Öffnen und Speichern von Netwerken
