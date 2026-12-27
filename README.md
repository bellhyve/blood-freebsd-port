# FreeBSD ports for Blood

Ports of [Blood](https://blood-lang.org), built from the FreeBSD branch at
[bellhyve/blood](https://github.com/bellhyve/blood/tree/freebsd):

- `lang/blood`: the compiler
- `sysutils/blood-tools`: `bgrep`, `bfd`, `bdu`, `bjq`, `bawk` and other tools written in Blood,
  which need neither the compiler nor LLVM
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
pkg install blood         # the compiler; brings in LLVM 21, about 2 GB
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
make install-missing-packages   # LLVM 21 as a package, not built from source
make install clean
```

Building needs LLVM 21 and about 13 GB of memory at 56 jobs. Use `MAKE_JOBS_NUMBER` to lower it.

The compiler runs on any amd64 CPU. Programs you make with `blood build` need AVX2 by default and
crash with an illegal instruction on older CPUs. Set `BLOOD_CPU=generic` to build for any amd64 CPU.

## How it bootstraps

The Blood compiler is written in Blood. If a recent enough `blood` is already installed, the port
builds the new compiler with it. Otherwise it uses a bootstrap compiler, built on FreeBSD 14.5 so
that it runs on every supported release. `make BLOOD_BOOTSTRAP=yes` always uses the bootstrap.

## Updating

1. Tag the fork `freebsd-<upstream version>.<yyyymmdd>` and set `DISTVERSION` to match in both ports.
2. Run `make makesum`, build, and install each port.
3. Make a new bootstrap, since upstream's source often needs a compiler newer than the last release.
   On the oldest supported FreeBSD, set `_BOOTSTRAP_VERSION` to `DISTVERSION`, run
   `make bootstrap-tarball`, attach the file to the fork's release for that tag, and run
   `make makesum` again. The nightly job's compiler for the same commit is the same thing.

4. Never publish a changed package under the same version: the CDN keeps each file for 30 days. Bump
   `PORTREVISION` instead.
5. After publishing, install from the live repo on a system that uses FreeBSD's `quarterly` packages,
   and run each program. Ours are built against `latest`.

Every merge from upstream is recorded in [MERGELOG.md](MERGELOG.md).
