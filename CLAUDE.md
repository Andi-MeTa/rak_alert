# CLAUDE.md – rak_alert

Zuerst `docs/entscheidungen.md` lesen, bevor das Repo durchsucht wird.

- Zweck: SOS-Firmware (Meshtastic) für den RAK WisMesh Tag, Build-Env `rak_wismeshtag`.
- Aufbau: `patch/apply_sos.py` baut die Änderungen per Ankerstellen in einen frischen Checkout von `meshtastic/firmware` ein. `.github/workflows/build.yml` kompiliert und veröffentlicht die `.uf2` als Release.
- Betroffene Upstream-Dateien: `src/input/InputBroker.{h,cpp}`, `src/buzz/buzz.{h,cpp}`, `src/modules/SystemCommandsModule.cpp`, `variants/nrf52840/rak_wismeshtag/platformio.ini`.
- Getestet gegen Meshtastic `v2.8.3.65961e2` (Anker vorhanden). Kompiliert wird nur in GitHub Actions.
- Der Nutzer arbeitet nicht mit der Konsole. Alles sollte über die GitHub-Weboberfläche bedienbar bleiben. Sprache: Deutsch.
- Gegenstück in der App: Tohoop (`Andi-MeTa/Tohoop`) muss Text mit `\u0007` als kritischen Alarm behandeln. Text „Entwarnung“ vom selben Knoten beendet den Alarm.
