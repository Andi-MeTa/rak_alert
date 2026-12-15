# Entscheidungen

## 2026-12-15 – Grundaufbau

- **Kein Fork der Meshtastic-Firmware.** Dieses Repo enthält nur ein Patch-Skript (`patch/apply_sos.py`) und den Build-Workflow. Der Workflow holt eine feste Meshtastic-Version, baut die Änderungen ein und kompiliert. Ein Update bedeutet nur, eine andere Versionsnummer einzutragen.
- **Änderungen über Ankerstellen statt Diff.** Fehlt eine Ankerstelle, bricht der Build mit einer klaren Meldung ab. Es entsteht nie still eine fehlerhafte Firmware.
- **Nur für den WisMesh Tag aktiv:** Steuerung über das Build-Flag `RAK_ALERT_SOS`, gesetzt nur in `env:rak_wismeshtag`.

## 2026-12-15 – Knopf und Alarm

- **Einfachklick löst den Hilferuf aus.** Grund: Kinder schaffen unter Stress keine Mehrfachklicks. Der Empfängerkreis ist nur der private Familienkanal (Primärkanal), ein Fehlalarm ist deshalb vertretbar.
- **10 s Sperre** gegen mehrfaches Auslösen durch hektisches Drücken.
- **Erkennungsmerkmal ist das Glockenzeichen 0x07 im Text.** Die Paket-Priorität `ALERT` wirkt nur in der Sendewarteschlange des Tags und kommt beim Empfänger nicht an.
- **Bestätigungston spielt auch bei Buzzer-Modus „nur Benachrichtigungen“.** Der Modus wird kurz übergangen und danach wiederhergestellt. Zusätzlicher tiefer Ton = keine GPS-Position.
- Der Ton bedeutet „vom Tag abgeschickt“, **nicht** „angekommen“. Eine Empfangsbestätigung ist ein möglicher Ausbau.
