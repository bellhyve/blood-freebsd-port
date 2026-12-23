# Upstream merge log

What each merge of upstream `dev` into the `freebsd` branch cost, newest first.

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
