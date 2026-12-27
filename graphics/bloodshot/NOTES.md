# Bloodshot on FreeBSD 15.1 (December 26, 2026)

What was tested with this port, and what is known to fail.

- The CLI and both sample films build with `lang/blood`, clang 21 and packages.
- Stills are right. `copper_relay` (150 frames, sound) and `celadon` (120 frames) render to complete MP4 files on Mesa's software Vulkan.
- **Fixed:** programs crashed after writing a movie. FreeBSD before 15.2 starts child processes on a 4 KiB heap block and overruns it when many libraries are loaded (https://bugs.freebsd.org/295991). `src/freebsd/spawn_stack.c` supplies a larger stack. Drop it when 15.1 and 14.5 are gone. Blood itself and `blood-tools` load too few libraries to be affected.
- Tests on 15.1 (`blood test src`): 1,896 of 1,928 pass.
  - 6 failures (ProRes 4444 and the video tests that use it) need FFmpeg's `zscale` filter, which FreeBSD's `ffmpeg` package leaves out (the `ZIMG` option). Only films with a transparent background use it. All 6 pass with `multimedia/bloodshot-ffmpeg`, a private copy the port runs by full path (`OWN_FFMPEG`, on by default). Drop both once `ZIMG` is on by default.
  - About 20 are ray-tracer checks on glass, photons and history. Upstream's Linux CI doesn't run them, so we don't know whether Linux passes.
  - The rest are unexplained: fonts, particles, canvas limits, LUT checks and the self-updater's file modes (a package doesn't use that).
- `project init` and `project render` work with the default engine. `--engine vulkan` and `--transparent` run `scripts/bloodshot`, so they need a source checkout.
- Not run: the window, a real GPU, hardware encoding.
- `renameat2` exists on 15.1; 14.5 is unchecked.
- Blood 0.0.24 rejects one line that Bloodshot's pinned 0.0.23 accepts (`src/verify/visual_text.blood`, a struct update from a borrowed element); `patch-src` clones it.
- Packages are built against FreeBSD's `latest` packages but must also run with `quarterly`, the default. Test the live package on a quarterly system: the first `bloodshot-ffmpeg` needed a newer `libx265` than quarterly has. It now carries its own x264 and x265, so `stage-qa` reports those two as undeclared.
