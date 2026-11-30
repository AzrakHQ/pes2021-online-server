<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/hero-dark.webp">
  <img src="docs/hero-light.webp" alt="PES 2021 private server: back online. Host your own server with one command; your friends add one file. A live match card shows karim 1–0 dani." width="100%">
</picture>

<h1 align="center">PES 2021 Online Server</h1>

<p align="center">Konami shut down PES 2021's online servers. This brings them back: free, open source, no accounts.</p>

<p align="center">
  <a href="https://github.com/AzrakHQ/pes2021-online-server/actions/workflows/program.yml"><img alt="Build" src="https://img.shields.io/github/actions/workflow/status/AzrakHQ/pes2021-online-server/program.yml?branch=main&label=build&style=flat&labelColor=0d1014&color=3ccf8e"></a>
  <a href="https://github.com/AzrakHQ/pes2021-online-server/releases/tag/program"><img alt="Latest server" src="https://img.shields.io/github/release-date/AzrakHQ/pes2021-online-server?label=latest%20server&style=flat&labelColor=0d1014&color=3ccf8e"></a>
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/github/license/AzrakHQ/pes2021-online-server?style=flat&labelColor=0d1014&color=3ccf8e"></a>
  <img alt="Host: Linux or Steam Deck" src="https://img.shields.io/badge/host-Linux%20%C2%B7%20Steam%20Deck-3ccf8e?style=flat&labelColor=0d1014&color=3ccf8e">
  <img alt="Players: Windows, Linux or Steam Deck" src="https://img.shields.io/badge/players-Windows%20%C2%B7%20Linux%20%C2%B7%20Steam%20Deck-3ccf8e?style=flat&labelColor=0d1014&color=3ccf8e">
</p>

<p align="center">
  <a href="https://azrakhq.github.io/pes2021-online-server/guide.html"><b>Play &amp; Host Guide</b></a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="https://azrakhq.github.io/pes2021-online-server/"><b>How It Works</b></a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="https://azrakhq.github.io/pes2021-online-server/guide.html#troubleshooting"><b>Troubleshooting</b></a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="server/README.md"><b>For Developers</b></a>
</p>

## What works

### Game modes
- **Quick Match** — instant matchmaking with friends, full 90-minute matches, fouls, cards, and half-time.
- **Friendly Match Lobby** — create password-protected rooms, pick your friend's room, and stay in the room for rematches.
- **Online Divisions** — 10 divisions, 10-match seasons, promotion and relegation, Elo ratings, and leaderboards.
- **Knockout Cups & Online Tournaments** — monthly **Friends Cup** plus custom or ready-made tournaments (World Cup, EURO, Champions League, and more) with optional group stages, one team per friend, extra time & penalties, Konami's own **bracket screen**, and Konami's **trophy ceremony** after the final.
- **Matchday** — standing Home vs. Away event where every match adds points for your side.
- **Online Co-op** — Casual Match with one human per side and CPU teammates.
- **Match Replays** — every online match is recorded; watch the newest 20 from **Online Tournament → Match Replays**.

### Squads, graphics & hosting
- **Custom squads & patches online** — drop an option file (`EDIT00000000`) or community patch CPK into the server and every player automatically downloads the same squads and graphics via the game's Live Update and Extra Update channels.
- **Built-in Game Data editor** — edit player stats, names, and team squads directly on the admin page and push updates to everyone.
- **Profiles, stats & fair play** — avatars, favourite team, Last 20 results, rankings, 3–0 forfeit for early exits, and a Match Block List.
- **Built-in relay & admin page** — automatic UPnP port forwarding, a built-in TURN/DTLS relay for strict routers, live match dashboard, league seasons, daily backups, Discord webhook notices, and one-click self-healing updates.

## How to use

### 1. Install the server

On a Linux PC or Steam Deck that stays on while you play:

```bash
curl -fsSL https://raw.githubusercontent.com/AzrakHQ/pes2021-online-server/main/run.sh | sh
```

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/step1-dark.webp">
  <img src="docs/step1-light.webp" alt="The install line runs in a terminal, the server starts in the background, and its admin page opens." width="88%">
</picture></p>

### 2. Invite your friends

Open the admin page → **Invite friends** → **Copy message**, and send it to your friends.

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/step2-dark.webp">
  <img src="docs/step2-light.webp" alt="The admin page with its Invite friends panel open: Copy message turns into Copied; the invite is pasted into a chat." width="88%">
</picture></p>

### 3. Add the mod (each friend)

Open the invite link, press **Download the mod**, and place `dinput8.dll` next to `PES2021.exe`.
On Linux or Steam Deck, also set the game's Steam launch options to:

```text
WINEDLLOVERRIDES="dinput8=n,b" %command%
```

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/step3-dark.webp">
  <img src="docs/step3-light.webp" alt="The friend's page with Download the mod; dinput8.dll lands in the game folder next to PES2021.exe." width="88%">
</picture></p>

### 4. Play

Go to **eFootball → Quick Match**. The first time you connect, the game asks for your player name.

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/step4-dark.webp">
  <img src="docs/step4-light.webp" alt="Matchmaking pairs karim and dani, then the match kicks off in the stadium." width="88%">
</picture></p>

> Want to run knockout cups, load an option file or patch, or set up Tailscale for friends behind CGNAT? Read the **[Play & Host Guide](https://azrakhq.github.io/pes2021-online-server/guide.html)**.

## FAQ

<details><summary><b>Is it free? Do I need an account?</b></summary>

Free and open source (MIT). No accounts: each copy of the mod is one player, and the game asks for a name the first time.
</details>

<details><summary><b>Can friends outside my home join?</b></summary>

Yes. The server opens your router's ports automatically using UPnP and includes a built-in relay. If it warns about closed ports or CGNAT, see the [networking &amp; Tailscale guide](https://azrakhq.github.io/pes2021-online-server/guide.html#far-away).
</details>

<details><summary><b>A friend can't connect</b></summary>

Make sure the host's server is running. The mod logs what it tried to `pes2021-online.log` in the game folder. See [Troubleshooting](https://azrakhq.github.io/pes2021-online-server/guide.html#troubleshooting).
</details>

<details><summary><b>The match ends right after kick-off</b></summary>

Both players should download the mod again from the invite link, and the host should update the server (admin page → **Server** → **Update now**).
</details>

<details><summary><b>How do I update or back up the server?</b></summary>

The admin page tells you when a new version is out—press **Update now** (players and results are kept, and failed updates roll back automatically). The server also creates a daily backup (keeping the last 7) under admin page → **Server** → **Backups**.
</details>

<details><summary><b>Can it post in Discord when someone wants to play?</b></summary>

Yes. Go to admin page → **Server** → **Discord** and paste a channel's webhook URL. The server posts when a friend is searching for a match and when a match finishes.
</details>

<details><summary><b>Does the mod change my game files?</b></summary>

No. It touches nothing outside the game folder and never modifies `PES2021.exe`. To uninstall, just delete `dinput8.dll`.
</details>

<details><summary><b>What doesn't work yet?</b></summary>

myClub, official Konami events/rankings, and Online Co-op with two or three humans on the same side.
</details>

<br>

<p align="center">
  <a href="https://azrakhq.github.io/pes2021-online-server/guide.html"><b>Play &amp; Host Guide</b></a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="https://azrakhq.github.io/pes2021-online-server/"><b>How It Works</b></a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="https://azrakhq.github.io/pes2021-online-server/protocol.html"><b>Protocol Write-up</b></a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="server/README.md"><b>For Developers</b></a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="LICENSE"><b>MIT License</b></a>
</p>

<p align="center"><sub>A fan preservation project by <a href="https://github.com/AzrakHQ">Azrak</a>. Not affiliated with Konami.</sub></p>
