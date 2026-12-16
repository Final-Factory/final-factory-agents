# Peered pair runs over two machines

Traps measured in w9125 (beast + biscuit, ffu PR #2255 b46eb9c1, 2026-12-13). SKILL.md names this file.

- A shard's `timeout -s TERM <dur+N>` counts from its launch, and a peered shard can wait minutes for the other
  leg's `peer ID ADDR` stdin line. Leg 1's `dur+180` killed its shard mid-run twice, losing leg A twice. Give the
  shard's timeout the whole expected wait too (`dur+900` worked), and time the leg from the follower's start.
- `tail -f cmd | ffu-server ...` leaves `tail` running after the server ends, so the script's `wait` hangs (and
  killing it by hand trips the process guard). Feed stdin from a subshell that ends by itself:
  `( until [ -s "$OUT/peer" ]; do sleep 0.3; done; cat "$OUT/peer"; until [ -e "$OUT/stop" ]; do sleep 1; done ) |
  timeout -s TERM $LIM ffu-server ...`, then `touch "$OUT/stop"`.
- A `--loose` shard runs at most 1024 ticks (about 51 s at 20 tps) past a dead peer's last ack, then halts with stderr
  `loose tick N waited 10 s at its floor F: ... out acked F-1, linked false`. Its follower then gets no tick and ends
  with `os error 10060` after its 30 s read timeout (MEASURED: shard 1 after a `kill -9` of shard 0; it also nearly
  stalled for about 36 s around a 10 s `kill -STOP`). Read a loose kill test's stats for that line before you call
  it a pass.
- `bench_queue.py timed --release` in a later shell call drops a ticket that call queued, not the one a background
  `timed` call still holds; that one is held until its background task ends. Queue your second ticket only after
  the first one's task has ended.

Traps measured in w9152 (biscuit + beast, ffu PR #2267 97fd6fd2, 2026-12-14):

- The cells battle (`crosscheck::cells_battle`, the world shard.rs's loose tests use) has no `--start`. Write it once:
  a throwaway `crates/ffu-headless/examples/<name>.rs` that writes `cells_battle().unwrap().encode()` to a file (932
  bytes at 97fd6fd2), `cargo run --release -p ffu-headless --example <name> -- FILE`, delete the example. Both legs run
  `--start world-file:FILE` (shard 0 `--host 1`, shard 1 `--host 2`); hand the file over with `publish_attachment`
  and its sha256.
- `( until [ -e "$OUT/stop" ]; do sleep 1; done ) | ffu-server ... &` then `wait $!` waits for the feeder too, so the
  script hangs after the shard's done line. Poll the server pid (`while kill -0 $PID; do sleep 1; done`) and touch
  `stop` once its done line is out, then `wait`. Never edit a script a running bash still reads.
- `replay-station` checks each record's logged previous hash and exits with an error on any difference, so rc 0 with
  N `hashes` is per-tick identity with the live run. The default snapshots prune a station's log to its last ~288
  ticks; pass `--snapshot-every 0` to every process (standbys too) when the whole run must replay.
- A `message_pair` message can arrive minutes late. Set a start time at least 8 minutes ahead and arm only on the
  other leg's explicit ack: w9152 lost a run when the host started at the old time and the other leg at the new one
  (the host's owner halted alone at loose tick 1024, its kill hit before the peer existed).

Traps measured in w9211 (lothdesktop + biscuit, ffu PR #2315 2093572d, 2026-12-14):

- On a big computer (biscuit) another session's exclusive bench ticket runs "bench quiet", which SIGSTOPs every
  other session's build-tool processes, ffu-server shards and followers included, for the whole ticket. Tickets
  t00000483/t00000484 (w8878) froze shard 1 for 32 s instead of a planned 20 s `kill -STOP` (own_delay_max_ms 32349),
  held its follower stopped 7.5 min (every probe line stamped at the ticket's end), and stopped the shard 13 s
  before a kill case's SIGKILL: both cases void. A leg on a big computer asks `mcp__machine__timed_place`
  (same_machine) and holds its own exclusive ticket (`bench_queue.py timed --minutes 30` in the background) across
  its cases. The 30 minutes start at the grant, which can come early: queue first, then set the case times with the
  other leg from the grant's "held until HH:MMZ" so every case ends inside it (w9211 re-timed both cases to fit).
- When a follower gap or own_delay is longer than the pause you made, grep the daemon log for "bench quiet" before
  you blame the code.
- Never `wait $PID` on a follower or shard without a limit: a SIGSTOPped process blocks `wait` forever (w9211's kill
  case never restarted its shard). Poll `kill -0 $PID` with a deadline, then `kill -CONT` and `kill -TERM` it.
- Bench quiet hits Windows shards too, and an xlarge Windows leg (lothdesktop) cannot shield itself: the harness
  refuses an exclusive bench ticket there (w1969, "call timed_place first"). In w9211 two exclusive tickets granted
  mid-run (w9208 at 22:55Z, w8880 at 23:37:54Z) suspended shard 0 and lost case 2c and the end of case 2d. Before you
  arm, wait until the machine's bench lock (the bench queue's `status`) shows no exclusive ticket holding or waiting,
  and log that status line every 20 s through the run, so a lost case can be matched to a grant.
- A suspended Windows shard looks hung, not dead: its tick trace stops, `control ... stop` never answers, and the
  process used under 1 s of CPU. PowerShell `(Get-Process -Id <pid>).Threads | Group-Object WaitReason` reads
  `Suspended` on every thread. Meanwhile its OS still accepts the peer's dials, so the other host's restarted shard
  piles up connections in CloseWait (about 130 in w9211's case 2c), never gets a hello, and parks the link after 1024
  ticks. That is the bench queue, not the PR; end the shard with `ff-leftovers end` and rerun.

Traps measured in w9305 (m5 + beast, ffu PR #2395 dc3091a9, 2026-12-16):

- A hard stop "N ticks after the move" must poll the shard's control port on ONE held TCP connection (send
  `status\n`, read one JSON line, every ~5 ms) and end the process at once (Python `Popen.kill()`, TerminateProcess on
  Windows). A shard behind the peers' clock (stderr `behind the peers' clock ... moves N ms later`) catches up in
  bursts: beast's shard 1 printed `took` at tick 203 and was at tick 443 a second later, so a poll that started
  `ffu-server control` per call ended it at tick 488, past two snapshots, and the case was redone. The
  held-connection poller ended it at exactly move+50 (202 -> 252).
- Never pull `tick` from a status line with a greedy regex (`sed 's/.*"tick":\([0-9]*\).*/\1/'`): status's `moves[]`
  entries carry their own `"tick"`, so the move's tick came back every time and the first stop never fired (the shard
  ran to 600 and exited 0). Parse the JSON (`st["tick"]`); the move shows in `moves[]` as the whole `took` line.

Traps measured in w9327 (m5 + beast, ffu PR #2401 f54a3f75, 2026-12-16; a kill 2-5 ticks after a move, inside
`RESEND_TICKS` = 8):

- The receiver cannot trigger its own kill from the move: over Tailscale beast's shard 1 printed `"move":"took"` (and
  wrote its `move-*-0000000002.bin`) only at its status tick 209-223 for a move at tick 200-201 (+9..+24), and a
  forked `ffu-server control status` per read on Windows lagged about 4 more ticks; three receiver-kill cases were
  void. What worked: kill blind at a status tick read over one kept-open control connection, then take the real kill
  tick from the reopen line's `tick` (a killed shard never logs a tick it did not run): A4 read 203, reopened at 206,
  move 202, +4.
- The move does not land on a fixed tick: `move 2 to 1` asked at status tick 198 landed at 199 on localhost and at
  200, 201 or 202 over Tailscale (7 runs, MEASURED); asked at 200 it landed at 202. Read the giver's `"move":"gave"`
  tick every run, and rerun the unkilled reference at that tick when it differs (the done hashes did not move with
  the move tick here: shard 0 `635c8f64d0a408d9`, shard 1 `85044301afbbec5b` at 199, 200, 201 and 202).
- After `kill -9 $PID` of a shard fed by `( until [ -e stop ]; ... ) |`, touch `stop` BEFORE `wait $PID`, else the
  wait hangs on the feeder and the shard is never reopened (w9327's first dry run).
- `message_pair` messages arrived up to 28 min late (an "armed R" sent 22:51Z read 23:19Z, after the other leg's
  1500 s limit had killed its shard). Start your shard first and tell the other leg it is waiting (a peered shard sits
  at tick 0 until its peer links, within its limit); don't wait for the other leg's "armed".
