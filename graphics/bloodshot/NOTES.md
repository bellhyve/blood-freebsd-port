# Bloodshot on FreeBSD 15.1 (December 26, 2026)

What was tested with this port, and what is known to fail.

- The CLI and both sample films build with `lang/blood`, clang 21 and packages.
- Stills are right. `copper_relay` (150 frames, sound) and `celadon` (120 frames) render to complete MP4 files on Mesa's software Vulkan.
- **Fixed:** programs crashed after writing a movie. FreeBSD before 15.2 starts child processes on a 4 KiB heap block and overruns it when many libraries are loaded (https://bugs.freebsd.org/295991). `src/freebsd/spawn_stack.c` supplies a larger stack. Drop it when 15.1 and 14.5 are gone. Blood itself and `blood-tools` load too few libraries to be affected.
- Tests on 15.1 (`blood test src`): 1,896 of 1,928 pass.
  - 6 failures (ProRes 4444 and the video tests that use it) need FFmpeg's `zscale` filter. FreeBSD's `ffmpeg` package is built without it (the `ZIMG` option). Only films with a transparent background use it, as ProRes 4444 or WebM; opaque films in those formats, 10-bit HEVC and AV1 don't. With a private `ffmpeg` 9.0.2 built with `--enable-libzimg` and put first in `PATH`, all 6 pass.
  - About 20 are ray-tracer checks on glass, photons and history. Upstream's Linux CI doesn't run them, so we don't know whether Linux passes.
  - The rest are unexplained: fonts, particles, canvas limits, LUT checks and the self-updater's file modes (a package doesn't use that).
- `project init` and `project render` work with the default engine. `--engine vulkan` runs `scripts/bloodshot`, so it needs a source checkout.
- Not run: the window, a real GPU, hardware encoding.
- `renameat2` exists on 15.1; 14.5 is unchecked.
