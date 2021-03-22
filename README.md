## Pipeflow

![alt text](img/screenshot-01.png "pipeflow")

# Was ist das?

Dises Programm ermöglicht das Berechnen von Druckverlusten in Rohnetzen. Mit einem Grapheneditor kann ein Netzwerk aus verschiedenen Componenten bestimmen Eigenschaften zusammen gesetzt werden. Über den Massenerhaltungssatz und verschiedene Reibungsmodelle lassen sich Druckverlust und Volumenstrom bestimmen.

# Installation

1. Abhängigkeiten installieren `python3 -m pip install networkx scipy matplotlib`

2. Repositroy klonen `git clone https://git.tu-berlin.de/hendrikberg/pipeflow`

3. Ausführen `python3 pipeflow/main.py`

Bei Bildschrimen mit hoher Pixeldichte kann der Umgebungsvariable 'SCALING' die Benutzeroberfläche skaliert werden. z.B. `SCALING=2 python3 pipeflow/main.py`

# Nächste Schritte
- CIBSE Guide Datenbank integrieren
