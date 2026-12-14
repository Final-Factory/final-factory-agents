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
