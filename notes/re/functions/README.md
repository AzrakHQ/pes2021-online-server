# Reverse-Engineering Archive (PES 2021 1.01.00)

> **Looking for human-readable documentation?**
> - **Players & Hosts:** [Play & Host Guide](../../../docs/guide.html)
> - **How It Works (Story & Architecture):** [docs/index.html](../../../docs/index.html)
> - **Protocol Write-up:** [docs/protocol.html](../../../docs/protocol.html)
> - **Online Functions, Error Codes & Command Catalogue:** [docs/functions.html](../../../docs/functions.html)
> - **Developer Setup & Code Layout:** [server/README.md](../../../server/README.md)

This folder is the **raw static reverse-engineering archive** for PES 2021 1.01.00 (Steam), preserving every binary address, struct offset, and live test log. Claims are tagged **[static]** (disassembly at cited address), **[log]** (observed traffic), **[inferred]**, or **[guess]**.

---

## Reports by area

### Networking, transport & relay
| File | What it covers |
|---|---|
| [wire.md](wire.md) | Fragment frames `0x70–0x72`, AES tier, `kps::dlcp`, NTL STUN extensions, VDPCHAT |
| [net.md](net.md) | NAT traversal, TURN relay (`ktc` client, TLS), game relay, `SEND/WATCH_TURN_ADDRESS_DATA` |
| [ktcdtls.md](ktcdtls.md) | TURN client DTLS framing (2-byte trailer, type byte) and relay requirements |
| [turncycle.md](turncycle.md) | Why TURN restarted every 21 s (DTLS socket port change every 10 s) and the fix |
| [turnlinkup.md](turnlinkup.md) | Relay-only match link-up and the address-label rule deciding which side initiates |
| [nettune.md](nettune.md) | `proto_opt` tuning tree, P2P↔TURN failover rules, `ntl_nat_type` bits, NAT test |
| [gncx_labels.md](gncx_labels.md) | `GNCX_0006` (DATAPACK compare), `SYNC_FAILED`, address-label deadlock analysis |

### Match flow, results & modes
| File | What it covers |
|---|---|
| [match.md](match.md) | Match-session state machine, peer notices, game queue, abnormal ends, `GET_SERVER_ENV`, reconnect |
| [results.md](results.md) | `GAME_RESULT` / `STATS` / `PLAYDATA_MATCH`, `WATCH_GAMEADDPOINT` verdict, divisions, rankings |
| [modes2.md](modes2.md) | Online Divisions (10-match season, `division_info`, `OC_RANK`), events, Matchday recipe |
| [matchday2.md](matchday2.md) | Matchday reply layouts (`compe_info.info_overview`, rewards, mainmenu) and squad round-trip |
| [tourney.md](tourney.md) | Online Tournament 1v1 competitions: path, reply layouts, `compe_regulation`, result notices |
| [rooms.md](rooms.md) | Free / MOM lobby, blocks, room lists, room flow, implementation spec for `pesrooms.py` |
| [lobby.md](lobby.md), [lobby2.md](lobby2.md) | Lobby menu placement; Team Play Lobby (SC-only limitation), room counters, room chat |
| [roomcrash.md](roomcrash.md), [roomlist.md](roomlist.md) | Room creation crash fixes (no duplicate player-list push, `psn_user_id` blob) and room-list filters |
| [coop.md](coop.md), [coop2.md](coop2.md) | Co-op matching, party rooms, and why 1.01.00 co-op stalled (fixed by mod 0.5.0 + `pescoop.py`) |
| [spectate.md](spectate.md), [spectate2.md](spectate2.md), [peslg_path.md](peslg_path.md) | Replay upload, encrypted HTTP chunk playback, PES League lobby watch-list path |

### Database, Live Updates, menus & messages
| File | What it covers |
|---|---|
| [db.md](db.md), [dbgaps.md](dbgaps.md) | `Player` / `Team` / `PlayerAssignment` layouts, 108 parameters, login checksums, save container |
| [live.md](live.md) | Live Update / Variation / Extra downloads (`CMD_GET_DLC_FILELIST`, SHA-256, version files) |
| [update.md](update.md) | Option file (`EDIT00000000`) layout, conversion to Live Update, Extra Update graphics |
| [datacheck.md](datacheck.md) | Peer DATAPACK check, match-layer timers, why a `RELOAD` push crashes the client |
| [menus.md](menus.md) | `CHECK_CHEAT` checksums, tamper report, news/announcements, profile, store |
| [messages.md](messages.md) | Message ID → string lookup, server-error dialog table, on-screen code formats |
| [survey.md](survey.md), [sweep.md](sweep.md), [misc.md](misc.md) | Catalogue counts, error codes, myClub/clans survey, enums, version gates, misc findings |

### Testing, flow engine & live logs
| File | What it covers |
|---|---|
| [flow.md](flow.md) | Game UI flow engine: current screen, live nodes, navigation & dialog calls (`tools/pesflow.py`) |
| [parsebench.md](parsebench.md) | Reply routing, running the game's own parsers on server bytes, in-game traffic tracing |
| [livetests.md](livetests.md) | Live test logs (TURN/DTLS, Live Update, reconnect, AFK, Friendly Match Lobby, crashes) |

---

## Extracted data (`data/`)
- `data/commands.json` — all 433 commands (area, transport, request keys, reply fields).
- `data/error_sites.json` — all 186 error-report sites (on-screen code, file, line, sub-code, nearby message).
- `data/player_param_map.json` — bit positions of all 108 player parameters in `Player.bin`.
- `data/server_errors.tsv` — all 764 `(command, ERR_*)` server replies with dialog kind and English text.
- `data/proto_opt_example.json` — example `GET_SERVER_ENV.proto_opt` tuning tree.
- `data/server_error_table.txt` — client table of `(command, ERR_*, message id)`.

---

## Analysis & test tools (`tools/`)

Requires `capstone` and `numpy` for binary analysis tools.

- **`pe.py` / `kb.py`** — PE sections, RTTI vtables, disassembly, and cached xref index (`PES_EXE` = path to `PES2021.exe`; ~10 s build, ~1.3 GB peak, cached in `tools/xref_cache/`). Commands: `cmd`, `fn`, `refs`, `callers`, `str`, `rtti`, `disp`.
- **`pesdb.py` / `cpk.py` / `cpkwrite.py` / `mklivedata.py`** — inspect CPK databases (`checksum`, `player`, `team`, `dump`) and build test Live Update CPKs.
- **`pessave.py` / `pesedit.py`** — inspect/repack PES save files (`SYSTEM`, `EDIT`, `LIVE`) and convert option files to Live Update CPKs.
- **`probe.py` / `pesflow.py` / `probesession.py` / `scenario.py` / `quickmatch.py` / `parsebench.py`** — debug probe client (`PROBE=1 sh build.sh`, `PES2021ONLINE_PROBE=<port>`, never distribute to players) for live memory inspection, UI navigation, scripted test scenarios, and testing replies directly against the game's own parsers.
- **`classmap.py` / `errtable.py` / `catalog.py`** — regenerate RTTI class maps, `error_sites.json`, and `commands.json`.
- **`testserver/`** — runtime test add-ons used during live experiments (see its `README.md`).

> Note: `../extract_schemas.py` also recognises keys compared via `std::string == const char*` (`0x140cf3990`), finding 1,907 additional reply fields across 108 commands. `server/pesserver/schemas.json` has not been regenerated yet because the server builds default replies from it—regenerate and run a full test match together.
