# A real Steam-lobby pair run from built players (w2056, 2026-10-24)

> **Refused since w100558 (2026-12-31).** Agent-started FF1 games run with `-ffNoSteam`, and `player_slots.py` refuses a run
> that needs Steam: its exit would sync the signed-in person's cloud. Do not work around it; report the run as needing
> Steam, for lothsahn's decision (game repo `Documentation/Agent-Players-Steam-Off.md`). Below is how it was done.

A fix that depends on Steam identity (the host matches a joiner by its Steam-verified account, e.g.
`ReclaimSupersession.TryFindAccountGhost`, PR #2400) needs a real Steam lobby on two machines under two
different Steam accounts. The `-ffAutomation*` harness can't give you one.

## The harness hosts only on localhost or Unity Relay

`LocalMultiplayerAutomationBootstrap.cs` (`CreateLocalMultiplayerLobbyParameters`, ~line 951) builds
non-Steam lobby parameters. A Steam lobby comes only from the title menu: Multiplayer → Host new game
(or Host saved game), then `NetworkedGameManager.HostNewMultiplayerGame`, then `SteamLobbyStartup.CreateLobby`.
The lobby id is logged nowhere, so the client joins by name: Multiplayer → Browse Games. Rename the
lobby in Game Settings ("w2056 slims host") so it is unique in the public list.

## Driving the title menu of a built player on Windows

- Launch through `player_slots.py launch ... -- -screen-fullscreen 0 -screen-width 1600 -screen-height 900
  -logFile <tmp> -ffAgentControl true -ffAgentControlDev true`. `GET /v1/screenshot` works at the title
  screen (`scripts/agent/peer.py <slot-substring> shot client <png>`); `/v1/command` answers 409 until a world runs.
- Agent control has no title-menu clicks. Use OS mouse input from PowerShell, in this order:
  `SetProcessDPIAware`; `ClientToScreen` on game-client coordinates; `ShowWindow(h,9)`;
  `SetWindowPos(h, HWND_TOPMOST=-1, 0,0,0,0, 3)`; tap Alt (`keybd_event 0x12` down/up);
  `SetForegroundWindow`; `SetCursorPos`; `mouse_event` 2 then 4. Without topmost + Alt the click lands
  on whatever window is in front. `SendKeys` `^a` plus the text edits the lobby name.
- Game-client coordinates at 1600x900: Multiplayer (230,451); Host new game (788,454); Host saved
  game (788,513); Browse Games (788,572); New Game dialog Tutorial toggle (692,432), Disable Enemies
  (692,484), Continue (1027,700); Game Settings name field (840,406), Play (1000,619) for a new game,
  (1000,634) for a saved game. The dialog remembers the last settings, so take a screenshot before
  you toggle anything.
- Seeing `Steam returned no lobby after creation completed.` (`SteamLobbyStartup.cs:144`) about 11 s
  after Play, while the log still says "Connected to Steam as user X", means the desktop Steam client
  is signed out (its window title is "Refresh Sign In"). Only a person can sign it back in: use
  `waiting_on_person`. Check the title first with
  `Get-Process steamwebhelper | ? MainWindowTitle`; it should read "Steam".
- A signed-out client is not always a person's job. If the Steam install's `logs/connection_log.txt`
  shows `RecvMsgClientLoggedOff('Logged In Elsewhere')` and then `not auto reconnecting due to Logged
  In Elsewhere`, another machine signed in to the same account (BEAST and m5 share slims20). After
  that, every line is `RecvMsgClientLogOnResponse() : 'Try another CM' / 'Failure', ignored since
  we're not waiting for a logon response`. This is not a network or CM fault: the client connects but
  never sends a logon. BEAST sat like this from 2026-10-25 to 2026-10-28 (w2461). When the saved login
  is there (`config/loginusers.vdf` with `RememberPassword "1"` for the account, and HKCU
  `Software\Valve\Steam` `AutoLoginUser`), a restart signs it straight back in: run
  `steam.exe -shutdown`, wait for steam.exe to exit, then `explorer.exe "C:\Program Files
  (x86)\Steam\steam.exe"`. Explorer becomes its parent, so FF Factory's reaper does not end it with
  your session. A `[Logged On] ... 'OK'` followed in seconds (w2462). This takes the account from the
  other machine, so first check nobody is using it there (m5: `ioreg -n Root -d1 -a` shows
  `CGSSessionScreenIsLocked` true). A password or a Steam Guard prompt is still a person's job.

## Hitting the ghost-supersession race

The client watchdog trips after 5 s with nothing applied (`ReconnectThresholds.WatchdogSeconds`). The
host closes a stalled client after about 10.75 s (`FlowControl:HardDrift`). Suspending the client
process can't reach the race:
- Under ~10.75 s, the frozen client never trips its watchdog. It resumes into a live stream and only
  catches up (7 s: "caught up after 5.9 s", no reconnect).
- Over that, the host has already closed the ghost before the rejoin, so you get the ordinary
  `ReclaimBySteamId` path (10.5, 13, 15, 16 and 19 s all did).

The race (`[Reconnect] Superseded(ghost=N) by client M`) came on its own during a Unity Relay outage.
The client's attempt 1 timed out after 10 s, and attempt 2 arrived while the ghost was still live.
To produce it on purpose, the connection must drop without freezing the client: block its network,
not its process.

## Space reconnect rounds at least 60 s apart

The client's attempt counter resets only after the 60 s probation (`ReconnectEngine.cs:487-490`,
`DesyncRecovery.cs:217` `ReconnectProbationSeconds`). Rounds 30-45 s apart share one budget of 4
attempts, and a fifth reconnect inside that window ends the session as terminal.

## Joining from the Steam friends list (w3851, 2026-11-11)

The friend side of a re-host check (PR #3414) joins through Steam, not the game's menu. On lothdesktop (Steam
`lothsahn`) BEAST's `slims20` is a friend under the nickname "Ben Ryding*"; it shows under In Game "Final Factory" once
the host's player runs, which is how to tell which row is the host.

- Open the list with `Start-Process steam://open/friends`. Read it with PrintWindow on the `steamwebhelper` process whose
  `MainWindowTitle` is "Friends List" (the ffu-drive `window_shot.ps1` with `Get-Process -Id`); scroll with
  `mouse_event(0x0800, ..., delta)` over it.
- lothdesktop runs at 200% scaling: after `SetProcessDPIAware`, screen pixels are twice the PrintWindow picture's. A
  desktop grab (`CopyFromScreen`) of the window's area shows the popup menu, which PrintWindow does not.
- Right-click the friend row, then left-click "Join Game" in the popup. Do not focus the friends window again between
  the two clicks: that closes the menu. A running player at the title menu (or on the "Session Ended" dialog) then
  joins by itself; no click in the game is needed. The log shows `Joined relay <id> in region <r>`; a re-hosted
  session gets a new relay id (w3851: us-west1, then us-central1), which proves the join reached the new session.
- The game's lobby browser is on the title menu only (Multiplayer > Browse Games; Back on the "Session Ended" dialog
  opens it too). From in game: Esc > Exit to Menu > Exit. Each refresh logs
  `[Lobby] List refresh: N lobbies from Steam, M listed, K older lobbies of the same host hidden`
  (`LobbyController.cs:208`): K > 0 means the per-host dedupe hid a stale lobby; N = 1 means Steam no longer returned
  the old one at all (what w3851 saw on 0276f6c5e8).
- The harness refuses a Bash command whose text holds the s-word for powering off (even a grep pattern for Netcode's
  "transport was shut-down" line) as a machine restart; grep for "Disconnect" instead.

## Disk

While you wait on a person, your temp folder's builds, helper scripts and `game_data.py snapshot`s can be
swept. Rebuild (with a build cache this is quick), keep helper scripts reproducible, and expect a settings
snapshot from before the wait to be gone.
