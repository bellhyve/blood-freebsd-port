# Upstream merge log

What each merge of upstream `dev` into the `freebsd` branch cost, newest first.

## 2026-12-31: `924ca0d8` to `b13f47b9`

- **Upstream:** 640 commits; the compiler now reports 0.0.28. **Conflicts:** 39 files, settled by the
  nightly job.
- **Stopped at first on our setup:** upstream changed the compiler store's format, and the old and new
  Mac compilers shared one store, so the new one found it "corrupt". They now use separate stores.
- **Fixed:** `blas.cblas` links the ports `openblas` from `/usr/local/lib` on FreeBSD (both test
  systems now have `openblas`), and a target-prune test counts FreeBSD's bit in its masks.
- **Suites:** 138 of 151 clean on 14.5 and 15.1. Outside the known list only two `kv` streaming
  tests and the `blake3` keyed test fail, and those fail on upstream's macOS build too.

## 2026-12-30: `95fa94e2` to `924ca0d8`

- **Upstream:** 328 commits, including the 0.0.27 release. **Conflicts:** 10 files, all settled by
  the nightly job.
- **Three failures were our test setup:** some tests build with a fixed compiler identity, and the
  test account kept its compiler cache between nights, so they linked objects from older compilers.
  Suites now start with empty caches.
- **Skipped on FreeBSD:** one new test of the development backend, which FreeBSD does not use.
- **Suites:** 138 of 149 clean on 14.5 and 15.1. Outside the known list only the `bdu` Phase 2 TUI
  tests fail, and upstream's compiler refuses them on macOS too.
- **Bootstrap:** still `0.0.26.20261229`, which builds this source on 14.5.

## 2026-12-29: Alex Dupre's range locks and 14.5 target (still at `95fa94e2`)

- **Taken from his `freebsd` branch, under his name:** `std/os/range_lock.blood` with its tests, and
  the versioned target `x86_64-unknown-freebsd14.5`. An unversioned one makes Clang define
  `__FreeBSD__` as 8.
- **Changed on top:** the table's lock is taken from `std.rt`, because only uncounted code may take a
  raw lock. The 14.5 minimum does not apply to `portbld`: 14.x packages are built on 14.4, so the
  packaged Clang on 14.5 reports `x86_64-portbld-freebsd14.4`.
- **Not a FreeBSD fault:** a whole-file lock and a range on the same file block each other even
  through one descriptor. macOS does the same with the lock type upstream uses there.
- **Suites:** 138 of 149 clean on 14.5 and 15.1; outside the known list only `blake3 keyed 4-chunk`
  fails repeatedly, as it does with upstream's own source on macOS.

## 2026-12-29: `725597a9` to `95fa94e2`

- **Upstream:** 227 commits. **Conflicts:** 2 files.
- **Alex Dupre's `freebsd-bootstrap`** is merged. The compiler now also accepts upstream's own
  four-variant `std.os.Os`, so it can check upstream's source directly.
- **Four failures we had blamed on upstream were ours:** the nightly job never compared them with a
  clean checkout, and now it does. Range locks called step-counted helpers from uncounted code; the
  other three were a guide size limit (two tests) and an expected CPU name.
- **Base Clang:** the nightly job builds the compiler with it on 14.5.
- **Suites:** 138 of 149 clean on 14.5 and 15.1. The only failure outside the known list, `blake3
  keyed 4-chunk`, fails on macOS with upstream's own source too.
- **Bootstrap:** still `0.0.26.20261229`; the result rebuilds itself identically.

## 2026-12-29: `0c2a6cc1` to `725597a9`

- **Upstream:** 1,406 commits, merged by two nightly runs: 870 up to `91cefb63`, then 536.
- **Conflicts:** 52 files, then 20.
- **File watching:** upstream's new `pkg/watch` suite found two faults in the port. FreeBSD queues
  `IN_MOVE_SELF` before the matching `IN_MOVED_FROM`/`IN_MOVED_TO`, so reads now reorder them. The
  descriptor guard is now a tagged `kqueue`, since `kcmp` could not tell a watcher from a later one
  that reused its numbers.
- **Freed memory:** it now goes back to the system (reported in anomalyco/blood#1259). Released slabs
  are remapped, programs default to `retain:false`, and `trim_heap` works.
- **Tests given FreeBSD arms:** CPU probes, duplicate `Poll.register`, `posix_spawnp` errors on 14.5,
  C debug info in the startup objects, and peak memory sampled on clock ticks.
- **Suites:** 137 of 149 clean on 14.5 and 15.1. Four failures outside the known list also fail on
  macOS.
- **Bootstrap:** the result rebuilds itself identically.

## 2026-12-27: `324b47f2` to `0c2a6cc1`

- **Upstream:** 298 commits.
- **Conflicts:** 22 files; 10 spots settled by rule, the rest by the agent, which also read 107 lines
  that depend on the operating system. The first night the job ran all of this unattended.
- **Fixed by hand afterwards:** two new tests read the write end of a pipe and expect an error.
  FreeBSD's pipes work in both directions, so the read waited forever; that check is skipped there.
- **Suites:** 135 of 148 clean on 14.5 and 136 on 15.1. No repeatable failure is new to FreeBSD.
- **Bootstrap:** the result rebuilds itself identically.

## 2026-12-26: `6a02c234` to `324b47f2`

- **Upstream:** 270 commits.
- **Conflicts:** 11 spots in 10 files, all settled by rule (`nightly/spelling.py`), without the agent.
- **Fixed by hand afterwards:** one test that expects clang and its tools to carry matching numbers,
  which FreeBSD's `clangNN` ports don't follow.
- **Suites:** 136 of 148 clean on 14.5 and 15.1. No repeatable failure is new to FreeBSD.
- **Bootstrap:** the nightly built its own starter compiler from the merged source. The result
  rebuilds itself identically.

## 2026-12-26: `32e0c702` to `6a02c234`

- **Upstream:** 910 commits since yesterday.
- **Conflicts:** 16, resolved by the agent, which also read 253 lines that depend on the operating
  system.
- **Fixed by hand afterwards:** upstream's `std.sys.shell_command` now runs `/bin/sh -c -- script`, and
  FreeBSD's `sh` runs the `--` as the command, so every shell command failed with 127. The `--` is
  left out on FreeBSD. The `SigpipeGuard` test had been doing nothing on FreeBSD and now runs.
- **Suites:** 136 of 148 clean on 14.5 and 15.1. No repeatable failure is new to FreeBSD.
- **Bootstrap:** the published `0.0.22.20261224` still can't build this. The result rebuilds itself
  identically.

## 2026-12-25: `932e591b` to `32e0c702`

- **Upstream:** 1028 commits since yesterday.
- **Conflicts:** 50, resolved by the agent, which also read 602 lines that depend on the operating
  system. With the checks in between, that took about an hour.
- **Fixed by hand afterwards:** upstream stopped caching C files with inline assembly it cannot vouch
  for, and FreeBSD's `<stdlib.h>` has a `.symver` line, so every C file including it was recompiled
  on each build. Blood also now runs the real `clang`, not the `clangNN` wrapper script.
- **Known difference:** with stdout closed and no `/dev/null`, writing to stdout raises `SIGPIPE`
  instead of failing with `EBADF`, because FreeBSD's pipes work in both directions.
- **Suites:** 136 of 148 clean on 14.5 and 15.1. No repeatable failure is new to FreeBSD.
- **Bootstrap:** the published `0.0.22.20261224` can no longer build this; yesterday's build can.
  The result rebuilds itself identically.

## 2026-12-24: `79237dc2` to `932e591b`

- **Upstream:** 718 commits, 2552 files, one day of work.
- **Conflicts:** 47, resolved by the agent in the nightly job (`nightly/`), which also read the 558
  lines upstream added that depend on the operating system. That took it 28 minutes.
- **FreeBSD gaps it found that compile without complaint:** wrong open flags in the test runner, no
  stack bounds for the profiler, and polling where kqueue works for waiting on a child to exit.
- **Fixed by hand afterwards:** a tab the agent lost in a table, three fingerprints, tests that left
  FreeBSD out, and a real bug: upstream's new linker search did not know the name `ld.lld21`, so with
  two LLVMs installed clang 21 could be paired with the older linker.
- **Suites:** 131 of 148 clean on 14.5 and 15.1. No repeatable failure is new to FreeBSD: four new
  ones fail on macOS with upstream's own source too.
- **Bootstrap:** the published `0.0.19.20261223` can no longer build this; the last release can. The
  result rebuilds itself identically.

## 2026-12-23: `47f9ad81` to `79237dc2`

- **Upstream:** 30 commits, 372 files.
- **Conflicts:** 2. Upstream had folded the per-OS native library code into one function whose
  catch-all would have silently ignored FreeBSD libraries.
- **Why so soon:** the suites failed on the merge below because of an unsound borrow checker change
  (#511) that upstream had reverted (#2775) an hour after the commit we took.
- **Suites:** 130 of 145 clean on 14.5, 131 on 15.1 and 15.2. No failure is new to FreeBSD: the new
  ones fail on macOS too.
- **Bootstrap:** still the published one; the result rebuilds itself identically.

## 2026-12-23: `0aa0cffa` to `47f9ad81`

- **Upstream:** 155 commits, 607 files, six hours of work.
- **Overlap:** 81 files changed on both sides; 10 had conflicts.
- **Missing FreeBSD cases the compiler found:** 2, both error hints.
- **Found by reading upstream's new lines:** about a dozen OS checks, nearly all in tests,
  that left FreeBSD out or gave it another system's behavior.
- **Bootstrap:** the published `0.0.19.20261223` bootstrap builds the merged source, and the
  result rebuilds itself identically.
