# rak_alert – SOS-Knopf für den RAK WisMesh Tag

Eigene Meshtastic-Firmware für den **RAK WisMesh Tag**. Ein **Einfachklick** auf den Knopf löst einen Hilferuf aus:

1. Textnachricht **„Hilfe“** mit Glockenzeichen (ASCII 0x07) auf dem **Primärkanal**. Das Paket geht mit Priorität `ALERT` raus.
2. Die **aktuelle Position** wird sofort gesendet.
3. Der Tag spielt eine **Bestätigungs-Tonfolge**: drei schnelle hohe Töne und ein langer Ton.
   Folgt danach noch ein **tiefer Ton**, hatte der Tag keine GPS-Position.

Eine Sperre verhindert, dass innerhalb von 10 Sekunden ein zweiter Alarm ausgelöst wird.
Alle anderen Knopffunktionen bleiben wie im Original (Doppelklick = Position, Dreifachklick = GPS an/aus, langer Druck = Aus).

## Firmware herunterladen

Rechts auf der Repo-Seite **Releases** öffnen, dann beim neuesten Release die Datei `firmware-rak_wismeshtag-….uf2` laden.

## Flashen

1. Den Tag per USB-Kabel an den Rechner anschließen.
2. Den **Reset-Knopf hinten zweimal kurz drücken**. Der Tag erscheint dann als USB-Laufwerk.
3. Die `.uf2`-Datei auf dieses Laufwerk ziehen. Der Tag startet danach von selbst neu. Die Einstellungen bleiben erhalten.

## Neu bauen / Meshtastic-Version wechseln

Reiter **Actions** → **Firmware bauen** → **Run workflow**. Bei Bedarf eine andere Meshtastic-Version eintragen (Tag-Name von github.com/meshtastic/firmware/tags).
Nach ca. 10–15 Minuten liegt ein neues Release bereit.

Bricht der Schritt „SOS-Änderungen einbauen“ ab, hat Meshtastic den Code umgebaut. In dem Fall muss das Skript `patch/apply_sos.py` angepasst werden.

## Empfang

- **Meshtastic-App:** Die Nachricht erscheint im Primärkanal.
- **Tohoop:** Die App muss Text mit dem Zeichen `\u0007` als kritischen Alarm behandeln. Das Prioritätsfeld wird nicht über Funk übertragen, das Glockenzeichen ist deshalb das einzige Merkmal.
