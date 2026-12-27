# PES 2021 Server für Windows

Windows-Portierung von [AzrakHQ/pes2021-online-server](https://github.com/AzrakHQ/pes2021-online-server) (Stand 51f1296). Python muss nicht installiert sein.

## Host

1. `firewall.bat` einmal als Administrator ausführen.
2. `start-lan.bat` starten und das Fenster offen lassen. Die Admin-Seite öffnet sich im Browser.
3. Strg+C beendet den Server.

Der LAN-Modus (`--lan`) öffnet keine Router-Ports und fragt weder die öffentliche IP noch Updates ab. Ohne `--lan` verhält sich der Server wie das Original (UPnP, Internet).

Hat der PC mehrere Netzwerke und erscheint die falsche Adresse: `set PUBLIC_IP=192.168.1.10` vor dem Start. Danach laden alle die Mod-Datei neu.

## Mitspieler

1. `http://<IP des Hosts>/` öffnen (oder `http://<IP>:8080/`) und **Download the mod** anklicken.
2. `dinput8.dll` neben `PES2021.exe` legen. Nötig ist das Steam-Original in Version 1.01.00.
3. Im Spiel **eFootball** öffnen, dann **Quick Match** oder **Friendly Match Lobby**.

Auf dem Host-PC legt der Server die Mod-Datei von selbst in den PES-Ordner. Abschalten: Admin-Seite oder `set AUTO_MOD=0`.

## Daten

Spieler, Ergebnisse, Zertifikate und Passwort liegen in `data\`. Der Ordner gehört nicht ins Internet. Wird er gelöscht, brauchen alle eine neue Mod-Datei.

## Ports

TCP 80, 443, 8080, 10000, 5349 und UDP 3478, 5350, 7600, 49160-49179. Zwingend sind 8080, 10000 und 3478.

## Selbst bauen

`server\packaging\build-windows.bat` (Python 3.11 bis 3.13) erzeugt `server\dist\pes2021-server.exe`. Die Mod-Datei `server\mod\dinput8.dll` ist mit MinGW über `server/mod/build.sh` gebaut.
