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

## 2026-12-15 – Entwarnung per langem Druck (verworfen)

- **Idee:** Ein Erwachsener vor Ort sendet per langem Druck „Entwarnung“, und Tohoop beendet den Alarm.
- **Stand:** Vorerst nicht eingebaut.
- **Technischer Haken:** Das Ereignis „langer Druck“ (ab 0,5 s) feuert auch dann, wenn man den Knopf zum Ausschalten hält (Ausschalten ab ca. 3,9 s). Würde man die Entwarnung einfach auf „langer Druck“ legen, ginge bei jedem Ausschalten eine Entwarnung raus.
- **Falls gewünscht:** Die Entwarnung beim Loslassen auslösen, und zwar nur bei einer Haltezeit von ca. 1–3 s. Das erfordert eine Änderung in `ButtonThread.cpp` (Ereignis `BUTTON_EVENT_LONG_RELEASED`).

## 2026-12-15 – Entwarnung per Dreifachklick (eingebaut)

- **Dreifachklick sendet „Entwarnung“** (ohne Glocke, Priorität HIGH) plus Position auf dem Primärkanal, danach drei absteigende Töne. Die SOS-Sperre wird dabei zurückgesetzt.
- Ersetzt die Original-Funktion GPS an/aus. Das GPS wird nur noch per App geschaltet.
- **Bewusst so entschieden vom Nutzer, trotz Hinweis von Claude:** Ein Kind, das in Panik mehrfach drückt, löst bei 2× nur „Position senden“ und bei 3× die Entwarnung aus, aber keinen Hilferuf. Der Tag wertet ein Klickmuster als Ganzes. Der Nutzer will 1× = Hilfe und 3× = Entwarnung trotzdem so haben.
