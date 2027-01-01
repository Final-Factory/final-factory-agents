# FFU crash reports and minidumps

Every ffu binary writes a crash report on a panic, and a monitor process writes a minidump on a native fault, to
`FFU_CRASH_DIR` when set, else the platform's folder (`%LOCALAPPDATA%\FinalFactoryUniverse\crashes` on Windows,
`~/Library/Logs/FinalFactoryUniverse/crashes` on macOS, `$XDG_STATE_HOME/ffu/crashes` on Linux), named
`crash-<app>-<ms>-<pid>.txt` or `.dmp`. Set `FFU_CRASH_DIR="$OUT/crashes"` for a run you start, so its reports stay
in your folder.

```sh
cargo build --release -p ffu-crash --features symbolicate --bin ffu-minidump
$B/ffu-minidump "$OUT/crashes/crash-ffu-<ms>-<pid>.dmp" $B/ffu        # the crashing stack with file:line
./tools/check_crash_report.sh $B/ffu-headless "$OUT/crash-check" $B/ffu-minidump   # plants a panic, segv and abort
```

The symbols come from the binary's own debug info (the release profile keeps it), so symbolicate with the exact
binary that crashed.
