#!/usr/bin/env python3
"""
rak_alert – SOS-Knopf fuer den RAK WisMesh Tag.

Baut die Aenderungen in einen frischen Checkout der Meshtastic-Firmware ein.
Jede Aenderung sucht eine feste Textstelle ("Anker"). Fehlt ein Anker
(z. B. weil Meshtastic den Code umgebaut hat), bricht das Skript mit einer
klaren Meldung ab, statt still eine kaputte Firmware zu bauen.

Aufruf:  python3 apply_sos.py <pfad-zur-firmware>
"""
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Einstellungen – hier kannst du Text und Sperrzeit anpassen
# ---------------------------------------------------------------------------
SOS_TEXT = "Hilfe"          # Nachrichtentext (das Glockenzeichen \a kommt automatisch davor)
SOS_SPERRE_MS = 10000       # so lange nach einem Alarm wird kein weiterer gesendet
ENTWARNUNG_TEXT = "Entwarnung"  # Text bei Dreifachklick (ohne Glocke)
# ---------------------------------------------------------------------------

root = Path(sys.argv[1] if len(sys.argv) > 1 else "fw")


def edit(rel, anchor, new, count=1):
    p = root / rel
    s = p.read_text(encoding="utf-8")
    if "RAK_ALERT" in s and new in s:
        print(f"= {rel}: schon gepatcht")
        return
    if anchor not in s:
        sys.exit(f"FEHLER: Ankerstelle in {rel} nicht gefunden:\n---\n{anchor}\n---\n"
                 "Vermutlich hat Meshtastic den Code geaendert. Bitte Claude Bescheid geben.")
    p.write_text(s.replace(anchor, new, count), encoding="utf-8")
    print(f"+ {rel}")


# 1) Neues Ereignis fuer den SOS-Knopf
edit("src/input/InputBroker.h",
     "INPUT_BROKER_SEND_PING = 0xaf,",
     "INPUT_BROKER_SEND_PING = 0xaf,\n    INPUT_BROKER_SEND_SOS = 0xb0, // RAK_ALERT\n    INPUT_BROKER_SEND_ALL_CLEAR = 0xb1, // RAK_ALERT")

# 2) Einfachklick auf SOS legen (nur wenn RAK_ALERT_SOS gesetzt ist)
edit("src/input/InputBroker.cpp",
     "            userConfigNoScreen.triplePress = INPUT_BROKER_GPS_TOGGLE;\n"
     "            UserButtonThread->initButton(userConfigNoScreen);",
     "            userConfigNoScreen.triplePress = INPUT_BROKER_GPS_TOGGLE;\n"
     "#ifdef RAK_ALERT_SOS\n"
     "            userConfigNoScreen.singlePress = INPUT_BROKER_SEND_SOS; // RAK_ALERT: Einfachklick = Hilfe\n"
     "            userConfigNoScreen.triplePress = INPUT_BROKER_SEND_ALL_CLEAR; // RAK_ALERT: Dreifachklick = Entwarnung\n"
     "#endif\n"
     "            UserButtonThread->initButton(userConfigNoScreen);")

# 3) Bestaetigungs-Tonfolge
edit("src/buzz/buzz.h",
     "void playClick();",
     "void playClick();\n"
     "void playSosConfirm(bool withPosition); // RAK_ALERT\n"
     "void playAllClearConfirm(); // RAK_ALERT")

buzz_cpp = root / "src/buzz/buzz.cpp"
s = buzz_cpp.read_text(encoding="utf-8")
if "playSosConfirm" not in s:
    s += r'''

// RAK_ALERT: eindeutige Tonfolge "Hilferuf ist raus".
// Drei schnelle hohe Toene, dann ein langer Ton. Ohne GPS-Position folgt
// zusaetzlich ein tiefer Ton. Spielt auch, wenn der Buzzer auf
// "nur Benachrichtigungen" steht – die Einstellung wird danach wiederhergestellt.
void playSosConfirm(bool withPosition)
{
    const auto savedMode = config.device.buzzer_mode;
    config.device.buzzer_mode = meshtastic_Config_DeviceConfig_BuzzerMode_ALL_ENABLED;
    ToneDuration melody[] = {{NOTE_E7, 100}, {NOTE_SILENT, 60}, {NOTE_E7, 100}, {NOTE_SILENT, 60},
                             {NOTE_E7, 100}, {NOTE_SILENT, 150}, {NOTE_G5, 500}};
    playTones(melody, sizeof(melody) / sizeof(ToneDuration));
    if (!withPosition) {
        ToneDuration noFix[] = {{NOTE_SILENT, 200}, {NOTE_C3, 600}};
        playTones(noFix, sizeof(noFix) / sizeof(ToneDuration));
    }
    config.device.buzzer_mode = savedMode;
}

// RAK_ALERT: Tonfolge "Entwarnung ist raus" – drei absteigende Toene.
void playAllClearConfirm()
{
    const auto savedMode = config.device.buzzer_mode;
    config.device.buzzer_mode = meshtastic_Config_DeviceConfig_BuzzerMode_ALL_ENABLED;
    ToneDuration melody[] = {{NOTE_G5, 250}, {NOTE_SILENT, 60}, {NOTE_E5, 250}, {NOTE_SILENT, 60}, {NOTE_C5, 500}};
    playTones(melody, sizeof(melody) / sizeof(ToneDuration));
    config.device.buzzer_mode = savedMode;
}
'''
    buzz_cpp.write_text(s, encoding="utf-8")
    print("+ src/buzz/buzz.cpp")
else:
    print("= src/buzz/buzz.cpp: schon gepatcht")

# 4) Was beim SOS passiert
sos_text_c = "\\a" + SOS_TEXT
edit("src/modules/SystemCommandsModule.cpp",
     '#include "modules/ExternalNotificationModule.h"',
     '#include "modules/ExternalNotificationModule.h"\n'
     '#include "Router.h"     // RAK_ALERT\n'
     '#include "buzz/buzz.h"  // RAK_ALERT\n'
     'static uint32_t rakAlertLastSos = 0; // RAK_ALERT: Sperre gegen Mehrfach-SOS')

edit("src/modules/SystemCommandsModule.cpp",
     "    // Power control\n    case INPUT_BROKER_SHUTDOWN:",
     f'''    // RAK_ALERT: Hilferuf (Glocke + Text) und Position auf dem Primaerkanal
    case INPUT_BROKER_SEND_SOS: {{
        if (rakAlertLastSos != 0 && millis() - rakAlertLastSos < {SOS_SPERRE_MS}UL) {{
            LOG_INFO("RAK_ALERT: SOS gesperrt (zu kurz nach dem letzten)");
            return true;
        }}
        rakAlertLastSos = millis();
        if (rakAlertLastSos == 0)
            rakAlertLastSos = 1;

        static const char sosText[] = "{sos_text_c}";
        meshtastic_MeshPacket *p = router->allocForSending();
        p->to = NODENUM_BROADCAST;
        p->channel = 0; // Primaerkanal
        p->want_ack = false;
        p->priority = meshtastic_MeshPacket_Priority_ALERT;
        p->decoded.portnum = meshtastic_PortNum_TEXT_MESSAGE_APP;
        p->decoded.payload.size = strlen(sosText);
        memcpy(p->decoded.payload.bytes, sosText, p->decoded.payload.size);
        service->sendToMesh(p, RX_SRC_LOCAL, true);
        LOG_INFO("RAK_ALERT: SOS-Text gesendet");

        service->refreshLocalMeshNode();
        const bool withPosition = service->trySendPosition(NODENUM_BROADCAST, true);
        LOG_INFO("RAK_ALERT: Position %s", withPosition ? "gesendet" : "nicht verfuegbar");

        playSosConfirm(withPosition);
        return true;
    }}
    // RAK_ALERT: Entwarnung (ohne Glocke) und Position auf dem Primaerkanal
    case INPUT_BROKER_SEND_ALL_CLEAR: {{
        rakAlertLastSos = 0; // nach Entwarnung ist sofort ein neuer Hilferuf moeglich
        static const char clearText[] = "{ENTWARNUNG_TEXT}";
        meshtastic_MeshPacket *p = router->allocForSending();
        p->to = NODENUM_BROADCAST;
        p->channel = 0; // Primaerkanal
        p->want_ack = false;
        p->priority = meshtastic_MeshPacket_Priority_HIGH;
        p->decoded.portnum = meshtastic_PortNum_TEXT_MESSAGE_APP;
        p->decoded.payload.size = strlen(clearText);
        memcpy(p->decoded.payload.bytes, clearText, p->decoded.payload.size);
        service->sendToMesh(p, RX_SRC_LOCAL, true);
        LOG_INFO("RAK_ALERT: Entwarnung gesendet");

        service->refreshLocalMeshNode();
        service->trySendPosition(NODENUM_BROADCAST, true);

        playAllClearConfirm();
        return true;
    }}
    // Power control
    case INPUT_BROKER_SHUTDOWN:''')

# 5) Nur fuer den WisMesh Tag einschalten
edit("variants/nrf52840/rak_wismeshtag/platformio.ini",
     "  -D WISMESH_TAG\n",
     "  -D WISMESH_TAG\n  -D RAK_ALERT_SOS\n")

print("Fertig: alle RAK_ALERT-Aenderungen eingebaut.")
