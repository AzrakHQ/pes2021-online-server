# pesserver: server internals

Player and host instructions are in the [main README](../README.md). This page covers hosting tips, troubleshooting, running
the server from source, building the program, and how the code is laid out.

## Hosting tips

- In a terminal: `pes2021-server` shows the server's live screen, `pes2021-server stop` stops it,
  `pes2021-server open` opens the admin page.
- Running the install line again repairs the setup and updates the server; players and results are kept.
  Options (after `sh -s --`): `--here` runs it in the terminal, `--no-autostart` doesn't start it at log-in,
  `--data DIR` keeps players and results somewhere else.
- PES 2021 on the host's own PC gets the mod by itself and keeps it up to date (see below).
- To play on another server, replace `dinput8.dll` with that server's file, or hold **Shift** while the game starts
  and paste its address.
- "Failed to connect with opponent": the two PCs can't reach each other directly. Everyone installs
  [Tailscale](https://tailscale.com), and the host runs the install line again with its Tailscale IP:
  `curl -fsSL https://raw.githubusercontent.com/AzrakHQ/pes2021-online-server/main/run.sh | PUBLIC_IP=100.x.y.z sh`
- Set up earlier with a join line? Undo it once, then use the file: Windows
  `irm https://azrakhq.github.io/pes2021-online-server/leave.ps1 | iex`, Linux
  `curl -fsSL https://azrakhq.github.io/pes2021-online-server/leave.sh | bash`.

## Troubleshooting

For a friend's problem, `pes2021-online.log` in their game folder usually says why. Still stuck?
[Open an issue](https://github.com/AzrakHQ/pes2021-online-server/issues) with that log and the host's `server.log`
(in the server's data folder).

### Players

| What you see | What to do |
|---|---|
| "Unable to connect to the server" | The host's server has to be running. If the log says *not found*, it's off or unreachable; if it says *bad proof*, ask the host for a fresh file. |
| The browser or antivirus warns about the file | Every `.dll` download gets this warning: choose **Keep**. Compare its SHA-256 with the one on your host's page (`Get-FileHash .\dinput8.dll` on Windows, `sha256sum dinput8.dll` on Linux). |
| No `pes2021-online.log` appears | The mod didn't load. It must sit next to `PES2021.exe`, named exactly `dinput8.dll` (not `dinput8 (1).dll`); look in `%TEMP%` too. On Linux or Steam Deck, check the launch option `WINEDLLOVERRIDES="dinput8=n,b" %command%`. |
| The match ends right after kick-off | Both players download the mod again, and the host updates the server. |
| "Failed to connect with opponent" | The two PCs can't reach each other: see [Friends far away](#friends-far-away). |
| Matchmaking searches forever | Two players must search in Quick Match at the same time. |
| Windows Firewall asks about PES 2021 | Click **Allow**: matches run directly between the two PCs. |
| A "no operation" message ends the match | The game's own rule: nobody touched the controller for about a minute. |

### Hosts

| What you see | What to do |
|---|---|
| "Router ports are closed" | Turn on **UPnP** in your router's settings and start the server again, or forward the ports it lists. |
| A warning about CGNAT | Your provider shares one public address between customers, so friends outside can't reach you: see [Friends far away](#friends-far-away). |
| It works here, but nobody else can connect | This computer's firewall blocks the ports. Ubuntu: `sudo ufw allow 80,443,8080,10000,5349/tcp` and `sudo ufw allow 3478,5350,7600,49160:49179/udp`. Fedora: `sudo firewall-cmd --permanent --add-port={80,443,8080,10000,5349}/tcp --add-port={3478,5350,7600,49160-49179}/udp && sudo firewall-cmd --reload` |
| "Port … is already in use" | Another server already runs on this computer: stop it, then paste the install line again. (The background service stops trying until then.) |
| The server stops when you log out | It was installed over SSH or on a computer without a desktop. Run `loginctl enable-linger` once. |
| After an update: "didn't start on this computer, so the server went back" | The new version failed to start twice and the one before was put back. Players and results are untouched; try the update again later. |
| Something else is broken | Paste the install line again: it repairs the server and keeps players and results. |

### Friends far away

The server opens your router's ports itself, and when two players' PCs can't reach each other it relays the match
through the host (a whole match was played that way between two homes on 2026-11-14). If friends still get "Failed to connect with opponent", or
the admin page warns about CGNAT, put everyone on one private network with [Tailscale](https://tailscale.com) (free):
everyone joins the host's network, the host runs the install line again with its Tailscale address, and friends
download the mod again.

```bash
curl -fsSL https://raw.githubusercontent.com/AzrakHQ/pes2021-online-server/main/run.sh | PUBLIC_IP=100.x.y.z sh
```

### Trusting a mod file

Only use a file from a host you trust, sent to you directly. It can only connect to that host's server: the server
proves it holds the secret key matching the file before the mod connects. GitHub builds the mod from `server/mod`,
the build is byte-for-byte reproducible, and a server's copy differs only in a 2 KB settings area (its key and
addresses). Every server shows the file's SHA-256 at `http://<server>/status`. The server stores each player's name,
Steam ID and results, and sees their IP address; during a match the two players' PCs connect directly.

## Run from source

Requires Python 3.10+.

```bash
pip install msgpack cryptography pyopenssl
cd server
sh mod/build.sh                          # the mod, mod/dinput8.dll (needs gcc-mingw-w64-x86-64); optional
python3 -m pesserver --data data         # same as the downloaded program: banner, admin page, feed
```

It creates its certificates, admin password and identity in `data/`, detects the LAN and public
addresses and opens the router ports with UPnP (`UPNP=0` disables it; `PUBLIC_IP=ADDR` pins one
address for every client). Without root on Linux, ports 80 and 443 are skipped: the pages move to
8080, and 8080 also answers HTTPS, which is where the mod sends the network test.
`python3 -m pesserver serve ...` is the bare development mode (`tools/pes.py restart`).

**The program:** `packaging/build.sh <name>` (PyInstaller) builds one file in `dist/`;
`packaging/smoke.py dist/<name>` checks it. `.github/workflows/program.yml` does both for Linux
(x64, arm64) and publishes the release that `run.sh` downloads. Hosts run Linux only.

| Port | Service | Module |
|---|---|---|
| 80/tcp | player pages: `/` instructions, `/join`, `/leave` (setup script picked by User-Agent) | `httpgate.py`, `web/` |
| 443/tcp | HTTPS `GateInfo.php` (NAT test) for join-line players and older mods; needs root on Linux | `httpgate.py` |
| 8080/tcp | web API (form POST → msgpack), HTTPS `GateInfo.php` for the mod (TLS told apart by the first byte), `/ca.crt`, the player pages, `/admin` (password) | `httpgate.py` |
| 10000/tcp | game gate: login, menus, matchmaking (NclMio protocol) | `gate.py`, `ncl.py` |
| 3478/udp | STUN binding (NAT test) | `stun.py` |
| 5349/tcp | built-in TURN relay, TLS (the first leg) | `turn.py`, `turnrelay.py` |
| 5350/udp | built-in TURN relay, DTLS with the game's framing (the leg the match uses) | `turndtls.py` |
| 49160–49179/udp | the relay's ports for match traffic (opened with UPnP) | `turnrelay.py` |
| 7600/udp | game-relay placeholder (logs only) | `stun.py` |

**Which address clients get:** with `--auto-net`, each client is told the address it can reach. A
client on a private network (LAN, Tailscale/ZeroTier, loopback) gets the local address it connected
to; a client from the internet gets the detected public IP (`netsetup.advertised_addr`).

Environment variables:

| Variable | Purpose |
|---|---|
| `PUBLIC_IP` / `PESSERVER_PUBLIC_ADDR` | pin the IP handed to clients in server/URL lists |
| `PESSERVER_HTTP_PORT` | port used in URL lists (default 8080) |
| `PESSERVER_RXLOG` | path of a JSONL log of every decoded message (optional) |
| `UPNP` | `0` = don't open router ports |
| `TURN` | `0` = don't run the built-in relay for players who can't connect directly (on by default: TLS 5349 + DTLS UDP 5350 + relay UDP 49160–49179, opened with UPnP; needs pyOpenSSL) |
| `UPDATE_CHECK` | `0` = don't ask GitHub whether a newer server is out |
| `BACKUPS` | `0` = don't make the daily backup of the database in `<data>/backups/` |
| `REPLAYS` | `0` = don't record match replays |
| `AUTO_MOD` | `0` = don't put the mod into PES 2021 copies on this computer |
| `ADMIN_PASSWORD` | fixed admin password (default: random, saved in `<data>/admin_password`) |
| `PESSERVER_NO_IPCHECK` | `1` = don't ask api.ipify.org for the public IP (UPnP only) |

Given on the install line (`curl … | UPNP=0 sh`), `PUBLIC_IP`, `UPNP`, `TURN`, `UPDATE_CHECK`, `AUTO_MOD`, `REPLAYS`,
`BACKUPS` and `PESSERVER_NO_IPCHECK` are saved in `<data>/server.env` and the background service keeps using them; a
later run changes only the ones it names, and one given empty (`curl … | PUBLIC_IP= sh`) is forgotten. Lines you add
to that file yourself (for example `SERVER_NAME=Friday Football`) stay. `ADMIN_PASSWORD` is saved as `<data>/admin_password`.

## Online Tournament competitions

Each month the server makes a "Friends Cup" (eFootball → Online Tournament) unless another competition
is running. Hosts can make, change, end and delete competitions on the admin page (Tournaments), or with the admin API (signed in; on the host's own PC no password is needed):

```bash
A=http://127.0.0.1:8080/admin/api
T=$(curl -s -X POST -H 'x-pes-local: 1' -d '{"local": true}' $A/login | python3 -c 'import json,sys; print(json.load(sys.stdin)["token"])')
# (from another PC: -d '{"password": "<the admin password>"}' instead)
curl -s -H "Authorization: Bearer $T" $A/tourneys                       # every competition with its table
curl -s -H "Authorization: Bearer $T" -X POST $A/tourneys/save -d '{"name": "Saturday Cup",
  "start": "2026-11-14 18:00", "end": "2026-11-14 23:00", "match_minutes": 6, "teams": [45, 50, 8, 7],
  "info": "Knock-out night: most points by 23:00 wins."}'                 # new (or change one: add "compe_id")
curl -s -H "Authorization: Bearer $T" -X POST $A/tourneys/end -d '{"compe_id": 101}'      # end it now
curl -s -H "Authorization: Bearer $T" -X POST $A/tourneys/delete -d '{"compe_id": 101}'   # remove it and its table
curl -s -H "Authorization: Bearer $T" -X POST $A/tourneys/monthly -d '{"on": false}'      # no monthly Friends Cup
```

`teams` are the game's team ids (national teams 1–14 are Europe, 45 Brazil, 50 Argentina; `notes/re/functions/tools/pesdb.py team <id>`
names any id). `match_minutes` is 5 to 30 (default 10). `info` is shown in the game under Competition Details → Competition
Outline. When a competition ends, each player sees their final position the next time they open Online Tournament.

### Knockout cups

A competition saved with `"format": "cup"` (admin page: Format → Knockout cup) is a knockout. With
`"third_place": true` (Format → Knockout cup with a third-place match) the two beaten semi-finalists also play for
third place:

1. Friends enter it with a team, as for any competition.
2. When everyone is in, the host makes the draw (admin page, or `tourneys/draw`). Nobody can enter after it: the
   game tells a late friend "Entries for this Competition are currently closed." Any number of players works;
   spare places in the first round are byes.
3. To play a tie, both players enter the cup and choose Start Match at the same time. The server pairs a player
   only with their opponent. A friend who chooses Start Match before their opponent is known just waits. A friend
   with nothing left to play (knocked out, or the cup is over) is not left searching: the game says "Unable to
   find opponent."
4. Every cup match that is level after 90 minutes goes to extra time and penalties, so every match has a winner:
   3 points in a group (the goals stay level), the next round in the knockout. The group matches have the same
   rules as the knockout because a game reads a competition's rules only when the player opens it.
5. The final's winner wins the cup. It ends by itself (after the third-place match too, when there is one) and
   everyone sees their final position.

**Groups first** (`"groups": 3`–`6`, the group size): everyone plays the others in their group once, or twice
with `"legs": 2`. The top two of each group go to the knockout (`"qualify": 1`: the winners only). With
`"fill": true` the best of the next place go through as well, enough for a knockout of 4, 8, 16 … (the EURO way:
six groups, twelve places and the four best third-placed). With few players the server makes fewer, bigger groups
so that every group leaves someone out. A cup without group settings can still draw groups of four from 6 players.

**One team per friend** (`"one_team": true`, any competition): a team another friend entered with is left out of
the game's team list. If two friends pick the same team at the same moment, the second one is told "Unable to
enter Competition as maximum capacity has been reached." and chooses again. The game's Capacity line shows how
many teams are taken.

**Ready-made cups**: the admin page's Start from list fills in a real tournament: World Cup, European
Championship, Copa América, Africa Cup of Nations, Asian Cup, Champions League, Europa League, Copa Libertadores
and AFC Champions League, with the teams PES 2021 has for them, in groups of four. The host can save their own
settings there too (Save as ready-made). Clubs can be chosen as well as national teams; the game groups them by
league on its team screen.

**Trophy ceremony**: a cup final ends with Konami's own ceremony, as in the game's offline cups: the winners
celebrate, the captain lifts the trophy under confetti, the team photo with the trophy, then the usual Full Time
screens. After a shootout it starts with the deciding penalty. Both friends need mod 0.8.2 (download the mod
again from the admin page); with an older mod on either side the final ends as before. Seen in a real game after a
shootout (mod 0.7.0); the fix for a final won in normal or extra time (0.8.1, 0.8.2) has not been seen in a real
final yet. How it works: [How the online functions work → cups](https://azrakhq.github.io/pes2021-online-server/functions.html#cups).

**Bracket**: once a cup's knockout is drawn, Rankings inside the cup opens Konami's own bracket screen (the
"Tournament Table" of the game's offline cups) instead of the points table, and it opens by itself when a friend
comes back to the cup after a cup match: every team with its flag, the scores and the winners' lines, the final
and the third-place match. Return goes back to the cup. Mod 0.8.0 or newer; the group stage keeps the table.

**Look** (`"look"`): the competition the game dresses the matches as: its loading screen, intro card,
scoreboard and boards, and the trophy of the ceremony. UEFA EURO 2020 (33), or one of Konami's own cups:
International Cup (27, a cup's default), American Cup (34), Asia-Oceanian Cup (35), African Cup (36), European
Club Championship (2). Plain (0, a league's default) has no ceremony.

A friend who never shows up: the host awards the tie to the opponent (3-0). A player the host deletes loses every
tie they are in, now or later, and does not go through from a group.

The game itself has no bracket screen online (the mod's bracket above lends it Konami's offline one), so the draw, the tables and the results are also shown in its
Competition Outline text (Online Tournament → Competition Details on the cup → Competition Outline; the game
offers it from the list of competitions, not from inside the cup), in the Rankings order inside the cup, on the
admin page and in the activity feed (and Discord). A match decided on penalties is marked "(PK)" in the game's
results list.

```bash
curl -s -H "Authorization: Bearer $T" -X POST $A/tourneys/save -d '{"name": "Winter Cup", "format": "cup"}'
curl -s -H "Authorization: Bearer $T" -X POST $A/tourneys/save -d '{"name": "EURO Night", "format": "cup",
  "groups": 4, "qualify": 2, "fill": true, "legs": 1, "one_team": true, "teams": [14, 7, 8, 5, 12, 6]}'
curl -s -H "Authorization: Bearer $T" -X POST $A/tourneys/draw -d '{"compe_id": 102}'      # as its rules say
curl -s -H "Authorization: Bearer $T" -X POST $A/tourneys/draw -d '{"compe_id": 102, "groups": false}'   # knockout only
curl -s -H "Authorization: Bearer $T" -X POST $A/tourneys/preset -d '{"name": "Office Cup", "format": "cup",
  "groups": 3, "teams": [8, 9, 45]}'                                    # a ready-made cup of your own
curl -s -H "Authorization: Bearer $T" -X POST $A/tourneys/award -d '{"compe_id": 102, "fid": 3, "winner": 7}'  # a no-show: 3-0
curl -s -H "Authorization: Bearer $T" -X POST $A/tourneys/undraw -d '{"compe_id": 102}'   # before any tie is played
```

## Players: names, Block, Move

Each copy of the mod is one player (its install id, sent on the mod's id line). The first time, the game asks for
a name; `pesserver/pesnames.py` stores it lowercased with `_` for spaces, `-` and `.` (letters of any language,
digits and `_`; at most 24), and refuses one that equals an existing name apart from case and those characters
(`ERR_ALREADYEXISTS`, "There is already a User with that name."). When a new copy asks for a taken name the server
keeps a *claim*: the activity feed and that player's panel offer **Move**, which puts the old player (name, rating,
results) on the new copy. **Block** makes a copy's sign-in fail with the game's "account suspended" message.

```bash
curl -s -H "Authorization: Bearer $T" -X POST $A/players/block -d '{"pid": 3, "on": true}'
curl -s -H "Authorization: Bearer $T" -X POST $A/players/move -d '{"pid": 3, "copy": "m:<install id>"}'   # copy: from the player's "claims"
```

## Current squads: a Live Update from an option file or a patch

Online modes reload the player database from the game files and the server's Live Update; they never use edit
data (an option file changes offline modes only; `notes/re/functions/update.md`). So the server turns an option file
into a Live Update: put a community option file (`EDIT00000000`, as it comes, from the
`Documents/KONAMI/eFootball PES 2021 SEASON UPDATE/…/save` folder of any PC) into `<data>/liveupdate/`. Within half a
minute `pesserver/pesoption.py` applies its edited players (abilities, skills, positions, names, nationality), team
names, squads (players, shirt numbers, order, captain, set-piece takers), formations and team tactics (attacking and
defensive styles, support range, defensive line, compactness) to the game's own tables and writes
`option-EDIT00000000.cpk` next to it, which every game then downloads, so all friends have the same squads online.
It needs PES 2021 (season update data pack) on the server's computer: the tables come from that copy's
`download/dt80_100E_x64.cpk`. Not carried over: kits, emblems and faces of the option file, coach and stadium
edits. Removing the option file removes its update (games keep what they downloaded until a newer one).
Proven live: a converted option file gave exactly the CHECK_CHEAT sums the model predicts. Offline Kick Off → Local
Match loads the Live Update too, so the same squads show there.

A community patch's CPK (no `version_wu.bin` or `version_xu.bin` of its own) put in the same folder is split in
two: its database tables (`common/etc/pesdb/*.bin`, unpacked if the patch compresses them, CRILAYLA,
`cpkread.crilayla`) become the Live Update `patch-<its name>`, so its players, teams and squads reach online play (a
Live Update makes the game reload all its tables); all its other files (faces, kits, emblems...) are copied as they
are into `extra-<its name>`, offered as the Extra Update below. Removing the patch removes both.

## Editing the game data on the admin page

The admin page's **Game data** view edits what friends get: find a player (name, name on shirt, nationality, age,
height, weight, position, stronger foot, playing style, the 13 positions, all abilities, skills and AI playing
styles) or a team (name, short name, squad: players, shirt numbers and order, the first 11 starting; a player added
to a club leaves his other club). Saved changes wait in `<data>/liveupdate/edits.json` until **Send to everyone**
builds `edits.cpk`: the Live Update offered until then (an option file's or a patch's, or the game's own data when
there is none) with the changes on top, at a higher version, so every game downloads it. When that update changes
(a new option file or patch), `edits.cpk` is built again on top of it with the changes that were sent
(`pesserver/gamedb.py`). Player ids are whole 32-bit numbers (0x32f and 0x4032f are two different players). Like
any Live Update it needs PES 2021 on the server's computer.

## Graphics: the Extra Update

A CPK with `common/etc/version/version_xu.bin` in the same folder is offered as the game's **Extra Update**
(`extra_file_list` of CMD_GET_DLC_FILELIST): the game downloads it at login into `download/ExtraUpdate.bin` and binds
it above all its data, at once and at every start. Unlike the Live Update it changes graphics: flags in the team
select turned to the update's pictures without a restart, and replaced kit textures were worn in a match (live
2026-11-22, `notes/re/functions/update.md`). Its
version file has four 10-byte fields: version (`1.02`; a game downloads only a higher one), `1.01.00`, the data pack
it needs (`1.00`: anything else and the game drops it) and a label. The game fetches it only over HTTPS, so it is
listed as `https://ntl.service.konami.net:8080/liveupdate/<name>`: the mod sends that name to this server, whose
certificate is made for it. Menu text (`eng/string/all.str`) did not change this way.

## The mod in PES 2021 on the server's own computer

`pesserver/gamesetup.py` finds PES 2021 copies (Steam libraries, `~/Games`) and, every minute while the game isn't
running, puts the mod into each copy without one and replaces this server's mod when the file it hands out changed
(a new mod version, new addresses), with the Wine `dinput8` override in the copy's prefix. Copies with another
server's mod, someone else's `dinput8.dll`, or one the host removed the mod from are left alone.
`GET/POST /admin/api/games/auto {"on"}` switches it (saved in `<data>/auto.json`); `AUTO_MOD=0` turns it off for a
development server.

## The host program on Linux: install, update, restart

`run.sh` downloads the program to `~/.local/share/pes2021-server/` and runs `pes2021-server install`
(`pesserver/hostctl.py`):

- a systemd user service, `~/.config/systemd/user/pes2021-server.service` (`PES_SERVICE=1`; exit code 75 means
  "restart me", 78 "a port I need is taken": the service doesn't retry that one), enabled unless `--no-autostart`.
  The running service brings this file up to date when a newer version writes it differently;
- `~/.local/share/applications/pes2021-server.desktop` ("PES 2021 Server": `pes2021-server open` starts the
  server if needed and opens the admin page) and `~/.local/bin/pes2021-server`;
- then it starts the service, opens `http://localhost:8080/admin` and shows the server's screen. `--here` runs it in
  the terminal instead.

A server in the background also writes its window's screen (the banner, activity lines and warnings, in colour) to
`<data>/console.log`, a new file at each start. `pes2021-server` with no arguments (`console`) shows it live, starting
the service if needed; Ctrl+C closes the view only. `pes2021-server stop` stops the service.

The admin page (Server → The server program) uses the admin API:

```bash
curl -s -H "Authorization: Bearer $T" $A/program                                 # version, update state, autostart, log
curl -s -H "Authorization: Bearer $T" -X POST $A/program/update -d '{"when": "now"}'   # or "idle", "cancel"
curl -s -H "Authorization: Bearer $T" -X POST $A/program/restart -d '{}'
curl -s -H "Authorization: Bearer $T" -X POST $A/program/stop -d '{}'
curl -s -H "Authorization: Bearer $T" -X POST $A/program/autostart -d '{"on": true}'
curl -s -H "Authorization: Bearer $T" -X POST $A/program/background -d '{}'      # a server in a terminal -> the service
```

An update downloads the release's `pes2021-server-linux-x64` (or `-arm64`) next to the program, checks it against
the release's `SHA256SUMS`, test-runs it (`pes2021-server selfcheck`), swaps it in and restarts (as a service:
exit 75 and systemd starts it again; in a terminal: in place). "idle" waits until no match is running.
The program it replaces is kept as `pes2021-server.old` until the new one is up. A new version that fails to
come up twice puts it back by itself (`hostctl.trial_begin`) and the Activity feed says so. `run.sh` checks a
download the same way (checksum, `selfcheck`) before it replaces the program.
`PESSERVER_RELEASE_URL` points both at another copy of a release (tests). Run from source, these report why they
can't work.

## Code layout

| Path | What |
|---|---|
| `pesserver/ncl.py` | wire codec: XOR + MD5 frame, Blowfish body, zlib + msgpack payload, session-key switch |
| `pesserver/pescmds.py` | command handlers for gate, account and menu; reply validation against `schemas.json` |
| `pesserver/pesmatch.py` | Quick Match queue and pairing, `CMD_WATCH_MATCHING` push, game relay info, peer notice relay |
| `pesserver/pesmatchday.py` | Matchday: one standing event (group stage only), Home/Away sides, the player's squad stored and returned, points per player and side |
| `pesserver/pesdivisions.py` | Online Divisions: D10 (bottom) to D1, ten-match seasons the game counts down, win 3 / draw 1 / loss 0, promotion and relegation on FINISH_SEASON; OC_RANK players get their own matchmaking queue |
| `pesserver/pesrooms.py` | Friendly Match Lobby: block, room list, create/join, player list, ready (ENTRY_GAME), owner start, back to the room after a match. Rules (never push a RELOAD list, etc.): `notes/re/functions/rooms.md` |
| `pesserver/pesreplay.py` | match replays: every online match is recorded (the games upload it) into `<data>/replays/`, newest 20 kept; watched from Online Tournament → Match Replays → Match List, served at `/r/<match_id>/<N>.enc`. `REPLAYS=0` turns it off |
| `pesserver/pestourney.py` | Online Tournament: friends' 1v1 competitions in the game's PES League screens (a monthly Friends Cup by default, or the host's own via `/admin/api/tourneys`): entry with a team, its own matchmaking queue, 3/1/0 points, rankings, match length, the results notice at the end |
| `pesserver/pescup.py` | knockout cups inside Online Tournament: the draw (groups optional), pairing only the two players of a tie, a third-place match, extra time and penalties in every cup match, the bracket in the Competition Outline text and on the admin page (and to the mod's bracket screen through `/mod/bracket`, the trophy ceremony through `/mod/final`, both in `httpgate.py`), awards for no-shows |
| `pesserver/pesmanner.py` | courtesy rating from early exits over the last 10 matches; the game's own warning dialogs |
| `pesserver/pesprofile.py`, `pesavatar.py` | player profiles (favourite team/player, comment, courtesy rating, Online Divisions and Matchday records) and avatars |
| `pesserver/pesresults.py`, `pesranking.py` | match history (Last 20 results), Play Analysis uploads, rankings (overall and per division) |
| `pesserver/pesblock.py` | Match Block List: blocked pairs are never matched |
| `pesserver/peswords.py` | the host's word filter: whole words or phrases in `<data>/blocked_words.txt` (one a line) are refused in player names, room names and profile texts |
| `pesserver/pesnames.py` | player names (lowercased, `_`, unique apart from case/spaces/`_-.`), claims and Move to a new copy, Block |
| `pesserver/announce.py` | news, messages to one player (their Information list), restart warning, lobby welcome notes |
| `pesserver/hostctl.py` | the Linux host program: `install` (systemd user service, apps-menu entry), `open`, `selfcheck`; update from the admin page (checksum, self-check, swap, restart), restart, stop, start when I log in |
| `pesserver/httpgate.py` | HTTP/HTTPS web API, `GateInfo.php`, `/ca.crt` |
| `pesserver/stun.py` | STUN responder |
| `pesserver/liveupdate.py`, `cpkread.py` | the host's Live Update: the newest CPK in `<data>/liveupdate/` is offered to every game (CMD_GET_DLC_FILELIST) and served at `/liveupdate/<name>`; build one with `notes/re/functions/tools/mklivedata.py` |
| `pesserver/pesoption.py`, `savefile.py`, `cpkwrite.py` | an option file or a patch CPK in the Live Update folder → its Live Update CPK (edit data layout, the save container, a CPK writer) |
| `pesserver/turn.py`, `turnrelay.py`, `turndtls.py` | the relay: TURN list and credentials; TURN over TLS (first leg, sends the dual-route directive); TURN over DTLS with the game's framing (second leg, the one the match uses). Details: `notes/re/functions/ktcdtls.md`, `turncycle.md`, `turnlinkup.md` |
| `pesserver/netsetup.py` | address detection, UPnP port mapping, per-client advertised address, startup banner; a keeper thread follows a network that comes up late, a new address or a restarted router (the relay then starts again with the new addresses) |
| `pesserver/identity.py` | the server's Ed25519 identity, signed notes and hellos for the mod, writing settings into the mod DLL |
| `pesserver/gamesetup.py` | PES 2021 on the server's own computer: finds the copies, keeps the mod in them up to date by itself (and the admin page's buttons) |
| `pesserver/modversion.py` | each player's mod version (from the mod's user agent on /mod/hello, /mod/final, /mod/bracket), shown in the admin page's player panel with a warning when it is older than the mod this server hands out |
| `pesserver/certs.py`, `updates.py` | the server's CA and TLS certificate; the "newer version is out" check |
| `pesserver/__main__.py` | command line: `host` (the program), `serve` (development) |
| `mod/` | the mod (`dinput8.dll`): MinHook hooks, Monocypher signatures, same-math functions from musl (`mod/musl-math/`, checked by `mod/test/mathcheck.c`), built by `mod/build.sh` (MinGW) |
| `packaging/` | PyInstaller build script, entry point and smoke test for the program |
| `pesserver/events.py` | live activity for the admin page: online players, match phases and scores, saved results |
| `pesserver/web/` | player page, `join.ps1` / `join.sh` (served with the server address filled in), Proton CA installer |
| `pesserver/schemas.json` | response schemas of ~400 commands, extracted from the client (`notes/re/extract_schemas.py`) |
| `pesserver/service.py`, `gate.py` | session handling and dispatch |
| `pesserver/accounts.py` | the SQLite database connection and its write lock; `once` makes a module's table setup run once per database |
| `pesserver/pesseason.py` | seasons of the admin page's league table: start a new one (the final table is kept), reopen the last |
| `pesserver/pesundo.py` | undo for the admin's Delete player: everything about the player is saved for 30 days and can be put back |
| `pesserver/pesbackup.py` | backups of the database in `<data>/backups/`: one a day (7 kept), on demand, download and restore from the admin page |
| `pesserver/pesdiscord.py` | optional notices in a Discord channel (a friend is searching, final scores) through a webhook the host pastes on the admin page; kept in `<data>/discord.json` |

Unhandled commands are logged as `UNHANDLED CMD_…` and answered with a bare `{result: NOERR}`, so
the client keeps its own defaults. Implementing a new command means adding an
`@cmd("CMD_…")` handler in `pescmds.py` or one of the feature modules (and importing the module in
`service.py`; a test checks that). The full protocol write-up is
[`docs/protocol.html`](../docs/protocol.html).

Tests: `python3 -m pytest` (in `server/`; run all of them, as the release build does).
