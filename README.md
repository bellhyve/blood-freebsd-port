# FreeBSD ports for Blood

Ports of [Blood](https://blood-lang.org), built from the FreeBSD branch at
[bellhyve/blood](https://github.com/bellhyve/blood/tree/freebsd):

- `lang/blood`: the compiler, `blood-dev` and the language guide
- `sysutils/blood-tools`: `bgrep`, `bfd`, `bdu`, `bjq`, `bawk` and other tools written in Blood,
  which run without the compiler
- `graphics/bloodshot` (experimental, FreeBSD 15 only for now): [Bloodshot](https://github.com/anomalyco/bloodshot),
  the code-first film studio
- `multimedia/bloodshot-ffmpeg`: the `ffmpeg` Bloodshot runs, with the `zscale` filter FreeBSD's package
  leaves out. It never replaces `multimedia/ffmpeg`.

They are maintained outside the upstream project, so please report FreeBSD problems to that fork.

**Supported:** FreeBSD 14.5 and later, and 15.1 and later, on amd64.

## Install

Signed packages for FreeBSD 14 and 15, as root:

```sh
mkdir -p /usr/local/etc/pkg/repos
fetch -o /usr/local/etc/pkg/blood.pub https://blood.freebsd-pkgmir.belltower.it/blood.pub
fetch -o /usr/local/etc/pkg/repos/blood.conf https://blood.freebsd-pkgmir.belltower.it/blood.conf
pkg update -r blood
pkg install blood-tools   # the tools
pkg install blood         # the compiler
pkg install bloodshot     # the film studio, experimental, FreeBSD 15 only
```

Run `blood-tools shim` and put `~/.blood/shims` first on your `PATH` to make `rg`, `fd` and `du` run
the Blood versions.

## Build from ports

```sh
git clone https://github.com/bellhyve/blood-freebsd-port.git
cp -R blood-freebsd-port/lang/blood /usr/ports/lang/
cp -R blood-freebsd-port/sysutils/blood-tools /usr/ports/sysutils/
cd /usr/ports/lang/blood
make install clean
```

FreeBSD's own Clang is enough. Building needs about 10 GB of memory at 64 jobs; use
`MAKE_JOBS_NUMBER` to lower it. WebAssembly needs LLVM 23, and fetching remote Blood packages needs
Git; the `LLVM` and `GIT` options install them.

The compiler runs on any amd64 CPU. Programs you make with `blood build` need AVX2 by default and
crash with an illegal instruction on older CPUs. Set `BLOOD_CPU=generic` to build for any amd64 CPU.

## How it bootstraps

The Blood compiler is written in Blood, so the port starts from a bootstrap compiler. It is built on
FreeBSD 14.5, so it runs on every supported release, and pinned separately from the source version.

## Updating

1. Tag the fork `freebsd-<upstream version>.<yyyymmdd>`, plus `.1` for a second one that day, and
   set `DISTVERSION` to match in both ports.
2. Run `make makesum`, build, and install each port.
3. Make a new bootstrap when the pinned one can't build the source. Set `BOOT_VERSION` to
   `DISTVERSION`, pack the nightly job's compiler for the same commit (or run `make build` and
   `make bootstrap-tarball` on the oldest supported FreeBSD), attach the file to the fork's release
   for that tag, and run `make makesum` again.
4. Never publish a changed package under the same version: the CDN keeps each file for 30 days. Bump
   `PORTREVISION` instead.
5. After publishing, install from the live repo on a system that uses FreeBSD's `quarterly` packages,
   and run each program. Ours are built against `latest`.

Every merge from upstream is recorded in [MERGELOG.md](MERGELOG.md).

## Credits

The `lang/blood` port is based on Alex Dupre's
[blood-freebsd-ports](https://github.com/alexdupre/blood-freebsd-ports), and the compiler takes its
FreeBSD target vocabulary from his [`freebsd-bootstrap`](https://github.com/alexdupre/blood/tree/freebsd-bootstrap).
