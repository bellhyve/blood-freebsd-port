# FreeBSD port for Blood

The `lang/blood` port of [Blood](https://blood-lang.org), built from the FreeBSD branch at
[bellhyve/blood](https://github.com/bellhyve/blood/tree/freebsd). It is maintained outside the
upstream project, so please report FreeBSD problems to that fork.

**Supported:** FreeBSD 14.5 and later, and 15.1 and later, on amd64.

## Install

```sh
git clone https://github.com/bellhyve/blood-freebsd-port.git
cp -R blood-freebsd-port/lang/blood /usr/ports/lang/
cd /usr/ports/lang/blood
make install-missing-packages   # LLVM 21 as a package, not built from source
make install clean
```

Building needs LLVM 21 and about 13 GB of memory at 56 jobs. Use `MAKE_JOBS_NUMBER` to lower it.

The compiler runs on any amd64 CPU. Programs you make with `blood build` need AVX2 by default and
crash with an illegal instruction on older CPUs. Set `BLOOD_CPU=generic` to build for any amd64 CPU.

## How it bootstraps

The Blood compiler is written in Blood. If `blood` is already installed, the port builds the new
compiler with it. Otherwise it downloads a bootstrap compiler, built on FreeBSD 14.5 so that it runs
on every supported release. `make BLOOD_BOOTSTRAP=yes` always uses the bootstrap.

## Updating

1. Tag the fork `freebsd-<upstream version>.<yyyymmdd>` and set `DISTVERSION` to match.
2. Run `make makesum`, build, and install the port.
3. Make a new bootstrap only when the current one can't build the new source. On the oldest
   supported FreeBSD, set `_BOOTSTRAP_VERSION` to `DISTVERSION`, run `make bootstrap-tarball`,
   attach the file to the fork's release for that tag, and run `make makesum` again.
