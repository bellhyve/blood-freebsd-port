# Upstream merge log

What each merge of upstream `dev` into the `freebsd` branch cost, newest first.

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
