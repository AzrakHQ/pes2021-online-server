# pesserver: Developer & Internals Guide

> **Just want to play or host?** Start with the [main README](../README.md) or the **[Play & Host Guide](https://azrakhq.github.io/pes2021-online-server/guide.html)** (tournaments, knockout cups, option files, patches, graphics, and troubleshooting).
>
> **Looking for the wire protocol or command reference?** See the [Protocol Write-up](https://azrakhq.github.io/pes2021-online-server/protocol.html) and [Online Functions & Command Reference](https://azrakhq.github.io/pes2021-online-server/functions.html).

This document covers running from source, building the server and mod, ports and environment variables, the Admin REST API, the Linux host service, and the codebase layout.

---

## Run from source

Requires **Python 3.10+**.

```bash
pip install msgpack cryptography pyopenssl
cd server
sh mod/build.sh                          # optional: builds mod/dinput8.dll (needs gcc-mingw-w64-x86-64)
python3 -m pesserver --data data         # full host mode: banner, admin page, UPnP, relay, live feed
```

On first run, `pesserver` generates its TLS certificates, Ed25519 identity key, and random admin password in `data/`, detects LAN and public IPs, and maps router ports with UPnP (`UPNP=0` disables UPnP; `PUBLIC_IP=ADDR` pins one address for all clients). Without root on Linux, ports 80 and 443 are skipped and port 8080 serves both HTTP and HTTPS (auto-detected from the first byte).

- **Bare development mode:** `python3 -m pesserver serve ...` (used by `tools/pes.py restart`).
- **Tests:** run all tests from `server/` (same suite as CI):
  ```bash
  python3 -m pytest
  ```
- **Standalone Linux binary:** `packaging/build.sh <name>` builds a single PyInstaller binary in `dist/`; `packaging/smoke.py dist/<name>` verifies it. `.github/workflows/program.yml` builds and publishes Linux `x64` and `arm64` releases for `run.sh`.

---

## Ports & networking

| Port | Service | Module |
|---|---|---|
| `80/tcp` | Player invite page (`/`), legacy `/join` & `/leave` scripts (skipped without root) | `httpgate.py`, `web/` |
| `443/tcp` | HTTPS `GateInfo.php` (NAT test) for older mods/join scripts (skipped without root) | `httpgate.py` |
| `8080/tcp` | Web API (form POST → msgpack), HTTPS `GateInfo.php` for mod (TLS auto-detected), `/ca.crt`, player pages, `/admin`, `/liveupdate/*`, `/r/*` replays | `httpgate.py` |
| `10000/tcp` | Game gate: login, menus, matchmaking, rooms, tournaments (NclMio protocol) | `gate.py`, `ncl.py` |
| `3478/udp` | STUN binding responder (NAT test) | `stun.py` |
| `5349/tcp` | Built-in TURN relay (TLS bootstrap leg, enabled by default) | `turnrelay.py` |
| `5350/udp` | Built-in TURN relay (DTLS/UDP match leg with ktc framing) | `turndtls.py` |
| `49160–49179/udp` | Built-in TURN relay media ports (opened via UPnP) | `turnrelay.py` |
| `7600/udp` | Game-relay placeholder (logs only; unused by P2P modes) | `stun.py` |

**Per-client advertised address (`--auto-net`):** clients connecting from a private network (LAN, Tailscale/ZeroTier, loopback) receive the local IP they connected to; clients from the internet receive the detected public IP (`netsetup.advertised_addr`).

### Environment variables

| Variable | Purpose |
|---|---|
| `PUBLIC_IP` / `PESSERVER_PUBLIC_ADDR` | Pin the IP handed to all clients in server/URL lists |
| `PESSERVER_HTTP_PORT` | HTTP port used in URL lists (default `8080`) |
| `PESSERVER_RXLOG` | Path to a JSONL log of every decoded client message (optional) |
| `UPNP` | `0` = disable automatic UPnP port forwarding |
| `TURN` | `0` = disable the built-in TURN/DTLS relay (on by default; requires `pyOpenSSL`) |
| `AUTO_MOD` | `0` = don't auto-install/update the mod in local PES 2021 copies |
| `REPLAYS` | `0` = disable automatic match replay recording |
| `UPDATE_CHECK` | `0` = don't check GitHub for newer server releases |
| `BACKUPS` | `0` = disable daily database backups in `<data>/backups/` |
| `ADMIN_PASSWORD` | Fixed admin password (default: random, saved in `<data>/admin_password`) |
| `PESSERVER_NO_IPCHECK` | `1` = don't query `api.ipify.org` for public IP detection |

When passed to the install line (`curl … | UPNP=0 sh`), `PUBLIC_IP`, `UPNP`, `TURN`, `UPDATE_CHECK`, `AUTO_MOD`, `REPLAYS`, `BACKUPS`, and `PESSERVER_NO_IPCHECK` are persisted in `<data>/server.env`. Re-running the installer updates only the variables you pass (passing an empty value like `PUBLIC_IP=` clears it). Custom lines you add to `server.env` (such as `SERVER_NAME=Friday Football`) are preserved.

---

## Linux host service (`run.sh` & `hostctl.py`)

`run.sh` downloads the latest release to `~/.local/share/pes2021-server/` and runs `pes2021-server install`:

- **Systemd user service:** `~/.config/systemd/user/pes2021-server.service` (`PES_SERVICE=1`, enabled unless `--no-autostart`). Exit code `75` requests a restart; exit code `78` means a required port is in use and stops retrying.
- **CLI & launcher:** installs `~/.local/bin/pes2021-server` (`pes2021-server`, `stop`, `open`, `selfcheck`) and `~/.local/share/applications/pes2021-server.desktop`.
- **Console mirror:** background runs write ANSI-coloured console output to `<data>/console.log`, tailed live by `pes2021-server`.
- **Safe self-updates:** downloads the release binary, verifies `SHA256SUMS`, runs `selfcheck`, keeps the old binary as `pes2021-server.old`, and automatically rolls back (`hostctl.trial_begin`) if the new binary fails to come up twice. Set `PESSERVER_RELEASE_URL` to point at a test mirror.

### Local PES 2021 auto-mod (`gamesetup.py`)
Every minute while PES 2021 isn't running, `pesserver/gamesetup.py` scans Steam libraries and `~/Games` and installs or updates this server's `dinput8.dll` (plus the Wine `dinput8` DLL override in the prefix's `user.reg`). Copies with another server's mod, a third-party `dinput8.dll`, or a mod manually removed by the host are left untouched. Toggle via `POST /admin/api/games/auto {"on": true|false}` or `AUTO_MOD=0`.

---

## Admin REST API

All endpoints live under `http://<host>:8080/admin/api` and take a bearer token from `/login` (on the host's own PC, `x-pes-local: 1` skips the password):

```bash
A=http://127.0.0.1:8080/admin/api
T=$(curl -s -X POST -H 'x-pes-local: 1' -d '{"local": true}' $A/login \
    | python3 -c 'import json,sys; print(json.load(sys.stdin)["token"])')
# From another PC: -d '{"password": "<admin password>"}'
```

### Tournaments & knockout cups
```bash
# List competitions and tables
curl -s -H "Authorization: Bearer $T" $A/tourneys

# Create or update a league competition (add "compe_id" to edit)
curl -s -H "Authorization: Bearer $T" -X POST $A/tourneys/save -d '{
  "name": "Saturday Cup",
  "start": "2026-11-14 18:00", "end": "2026-11-14 23:00",
  "match_minutes": 6, "teams": [45, 50, 8, 7],
  "info": "Most points by 23:00 wins."
}'

# Create a knockout cup (with optional group stage, third-place match, one team per friend, competition look)
curl -s -H "Authorization: Bearer $T" -X POST $A/tourneys/save -d '{
  "name": "EURO Night", "format": "cup", "third_place": true,
  "groups": 4, "qualify": 2, "fill": true, "legs": 1,
  "one_team": true, "look": 33, "teams": [14, 7, 8, 5, 12, 6]
}'

curl -s -H "Authorization: Bearer $T" -X POST $A/tourneys/draw    -d '{"compe_id": 102}'                   # draw groups/bracket
curl -s -H "Authorization: Bearer $T" -X POST $A/tourneys/draw    -d '{"compe_id": 102, "groups": false}'  # knockout only
curl -s -H "Authorization: Bearer $T" -X POST $A/tourneys/undraw  -d '{"compe_id": 102}'                   # before any tie is played
curl -s -H "Authorization: Bearer $T" -X POST $A/tourneys/award   -d '{"compe_id": 102, "fid": 3, "winner": 7}' # 3-0 no-show award
curl -s -H "Authorization: Bearer $T" -X POST $A/tourneys/preset  -d '{"name": "Office Cup", "format": "cup", "groups": 3, "teams": [8, 9, 45]}'
curl -s -H "Authorization: Bearer $T" -X POST $A/tourneys/end     -d '{"compe_id": 101}'
curl -s -H "Authorization: Bearer $T" -X POST $A/tourneys/delete  -d '{"compe_id": 101}'
curl -s -H "Authorization: Bearer $T" -X POST $A/tourneys/monthly -d '{"on": false}'                       # toggle monthly Friends Cup
```

> `teams` are internal PES 2021 team IDs (`notes/re/functions/tools/pesdb.py team <id>` looks up any ID). `look` selects the competition presentation & trophy ceremony (`33` UEFA EURO 2020, `27` International Cup, `34` American Cup, `35` Asia-Oceanian Cup, `36` African Cup, `2` European Club Championship, `0` Plain). Mod `0.7.0+` is required for trophy ceremonies and `0.8.0+` for Konami's bracket screen.

### Players & moderation
Each mod install carries a unique install ID. Names are normalized by `pesnames.py` (lowercased, `_` for spaces/`-`/`.`, max 24 chars, unique modulo case/punctuation). When a new install requests an existing name, a *claim* is recorded so the host can move the old account over.

```bash
curl -s -H "Authorization: Bearer $T" -X POST $A/players/block -d '{"pid": 3, "on": true}'
curl -s -H "Authorization: Bearer $T" -X POST $A/players/move  -d '{"pid": 3, "copy": "m:<install id>"}'
```

### Host program control
```bash
curl -s -H "Authorization: Bearer $T" $A/program                                       # version, update state, autostart, log
curl -s -H "Authorization: Bearer $T" -X POST $A/program/update     -d '{"when": "now"}' # or "idle", "cancel"
curl -s -H "Authorization: Bearer $T" -X POST $A/program/restart    -d '{}'
curl -s -H "Authorization: Bearer $T" -X POST $A/program/stop       -d '{}'
curl -s -H "Authorization: Bearer $T" -X POST $A/program/autostart  -d '{"on": true}'
curl -s -H "Authorization: Bearer $T" -X POST $A/program/background -d '{}'
```

---

## Live Update, Option Files, Patches & Extra Updates (internals)

Online modes reload the player database from the base CPKs + the server's **Live Update**—they never read local edit data (`EDIT00000000`). The server bridges this automatically by watching `<data>/liveupdate/` (requires a local copy of PES 2021's `download/dt80_100E_x64.cpk` on the server host for base tables):

- **Option file (`EDIT00000000`):** `pesoption.py` applies edited players (abilities, skills, positions, names, nationality), team names, squads (players, shirt numbers, order, captain, set-piece takers), formations, and team tactics onto the base tables and builds `option-EDIT00000000.cpk`. Cosmetic items in option files (kits, emblems, faces, coaches, stadiums) are not carried over.
- **Community patch CPK:** a CPK without `version_wu.bin`/`version_xu.bin` is split in two—its `common/etc/pesdb/*.bin` tables (decompressed via `cpkread.crilayla` if needed) become the Live Update `patch-<name>`, and all remaining assets (faces, kits, emblems) become `extra-<name>` served as the Extra Update.
- **Admin Game Data editor (`gamedb.py`):** edits are staged in `<data>/liveupdate/edits.json`. Pressing **Send to everyone** builds `edits.cpk` layered on top of whichever Live Update is active at a higher version number, and automatically rebuilds when the underlying option file or patch changes. Player IDs are full 32-bit integers (`0x32f` and `0x4032f` are distinct).
- **Extra Update (`extra_file_list`):** a CPK containing `common/etc/version/version_xu.bin` (four 10-byte fields: version e.g. `1.02`, `1.01.00`, required data pack `1.00`, label) is served over HTTPS at `https://ntl.service.konami.net:8080/liveupdate/<name>`, downloaded into `download/ExtraUpdate.bin`, and mounted above base assets for graphics (flags, kits, faces). Menu strings (`eng/string/all.str`) are not overridden this way.

---

## Code layout

### Core & wire protocol
| Path | Responsibility |
|---|---|
| `pesserver/__main__.py` | CLI entry point: `host` (default) and `serve` (dev) |
| `pesserver/ncl.py` | NclMio wire codec: XOR + MD5 frame, Blowfish body, zlib + msgpack, session-key switch, multi-frame fragmentation |
| `pesserver/gate.py`, `service.py` | TCP gate loop, session bookkeeping, `@cmd` dispatch |
| `pesserver/httpgate.py` | HTTP/HTTPS web API, `GateInfo.php`, `/ca.crt`, `/liveupdate/*`, `/r/*`, admin & player pages |
| `pesserver/pescmds.py` | Gate, account, and menu command handlers; reply validation against `schemas.json` |
| `pesserver/schemas.json` | Response schemas for ~400 commands extracted from `PES2021.exe` (`notes/re/extract_schemas.py`) |
| `pesserver/accounts.py` | SQLite connection, write lock, and one-time table migrations (`once`) |

### Game modes & player features
| Path | Responsibility |
|---|---|
| `pesserver/pesmatch.py` | Quick Match queue, `CMD_WATCH_MATCHING` push, peer notice relay, match phases, goals, verdicts |
| `pesserver/pesrooms.py` | Friendly Match Lobby: blocks, room list, create/join, ready, owner start, post-match rematch |
| `pesserver/pesdivisions.py` | Online Divisions: D10–D1, 10-match seasons, promotion/relegation, `OC_RANK` queue |
| `pesserver/pesmatchday.py` | Matchday: standing Home/Away event, squad round-trip, player & side points |
| `pesserver/pescoop.py` | Online Co-op: 1-human-per-side Casual Match, co-op level/profile, follow list |
| `pesserver/pestourney.py`, `pescup.py` | Online Tournament (monthly Friends Cup + custom leagues) and Knockout Cups (groups, bracket, trophy ceremony, no-show awards) |
| `pesserver/pesreplay.py` | Match replay recording (`<data>/replays/`, newest 20) and encrypted chunk playback (`/r/<id>/<N>.enc`) |
| `pesserver/pesprofile.py`, `pesavatar.py` | Player profiles (favourite team/player, intro, stats) and 128×128 avatars |
| `pesserver/pesresults.py`, `pesranking.py` | Last 20 match history, Play Analysis uploads, overall & division rankings |
| `pesserver/pesmanner.py`, `pesblock.py`, `peswords.py`, `pesnames.py` | Courtesy ratings & warnings, Match Block List, `blocked_words.txt` filter, normalized names/claims/blocks |
| `pesserver/announce.py` | Online Information news, main-menu pop-ups, pre-match notices, maintenance warnings, kick reasons |

### Squads, Live Updates & Extra Updates
| Path | Responsibility |
|---|---|
| `pesserver/liveupdate.py`, `cpkread.py`, `cpkwrite.py` | Live Update / Extra Update serving (`CMD_GET_DLC_FILELIST`), CPK reader (incl. CRILAYLA), CPK writer |
| `pesserver/pesoption.py`, `savefile.py` | `EDIT00000000` decryption/parsing and option-file / patch-CPK conversion |
| `pesserver/gamedb.py` | Admin Game Data editor and layered `edits.cpk` builder |

### Networking, relay, mod & host management
| Path | Responsibility |
|---|---|
| `pesserver/stun.py` | RFC 5389 STUN responder for the NAT test |
| `pesserver/turn.py`, `turnrelay.py`, `turndtls.py` | Built-in TURN relay: credentials, TLS bootstrap leg, DTLS/UDP leg with ktc framing |
| `pesserver/netsetup.py` | LAN/public IP detection, UPnP port mapping, CGNAT check, per-client address selection, network watcher |
| `pesserver/identity.py`, `certs.py` | Ed25519 server identity, signed `/mod/hello` & `/mod/note`, DLL config stamping, local CA/TLS certs |
| `pesserver/modversion.py`, `gamesetup.py` | Player mod-version tracking; auto-installing/updating the mod in local PES 2021 copies |
| `pesserver/hostctl.py`, `updates.py` | Linux systemd service install, CLI commands, checksummed self-update with trial rollback |
| `pesserver/events.py`, `pesseason.py`, `pesbackup.py`, `pesundo.py`, `pesdiscord.py` | Admin dashboard state, league seasons, daily DB backups/restore, 30-day player-delete undo, Discord webhooks |
| `pesserver/web/` | Admin UI (`admin.html`), player invite page (`index.html`), legacy `join.ps1`/`join.sh` |
| `mod/` | `dinput8.dll` proxy (MinHook, Monocypher, musl math functions in `mod/musl-math/`), built via `mod/build.sh` |
| `packaging/` | PyInstaller build script and smoke test |

### Adding a new command
Unhandled commands are logged as `UNHANDLED CMD_…` and answered with a bare `{result: "NOERR"}` so the client keeps its own defaults. To implement one, add a `@cmd("CMD_…")` handler in `pescmds.py` or a feature module and ensure the module is imported in `service.py` (verified by tests).

---

## Hosting tips & troubleshooting

For the full player & host guide—including knockout cups, option files, patches, and every common error—see **[Play & Host Guide → Troubleshooting](https://azrakhq.github.io/pes2021-online-server/guide.html#troubleshooting)**.

### Hosting tips {#hosting-tips}
- Terminal commands: `pes2021-server` (live console), `pes2021-server stop`, `pes2021-server open` (admin page).
- Re-running the install line repairs/updates the server while keeping players and results. Installer flags (after `sh -s --`): `--here`, `--no-autostart`, `--data DIR`.
- Switch servers: replace `dinput8.dll`, or hold **Shift** while launching PES 2021 and paste the new server's address.
- Undo an older join-script setup: Windows `irm https://azrakhq.github.io/pes2021-online-server/leave.ps1 | iex` · Linux `curl -fsSL https://azrakhq.github.io/pes2021-online-server/leave.sh | bash`.

### Troubleshooting {#troubleshooting}
Check `pes2021-online.log` in the player's game folder and `server.log` in the host's data folder. Still stuck? [Open an issue](https://github.com/AzrakHQ/pes2021-online-server/issues) with both logs.

### Friends far away (CGNAT / Tailscale) {#friends-far-away}
If friends still see *"Failed to connect with opponent"* or the admin page warns about CGNAT, put everyone on a free [Tailscale](https://tailscale.com) network, re-run the installer with your Tailscale IP, and have friends re-download the mod:

```bash
curl -fsSL https://raw.githubusercontent.com/AzrakHQ/pes2021-online-server/main/run.sh | PUBLIC_IP=100.x.y.z sh
```
