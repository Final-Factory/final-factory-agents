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
