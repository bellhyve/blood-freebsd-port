# Bloodshot on FreeBSD 15.1 (trial, December 26, 2026)

Bloodshot `fa47898` with `bloodshot-fa47898.patch`, and Blood's `pkg/ui` snapshot with `pkg-ui.patch`.

- The CLI and both sample films build with `lang/blood`, clang 21 and packages.
- Stills are right. `copper_relay` (150 frames, sound) and `celadon` (120 frames) render to complete MP4 files on Mesa's software Vulkan.
- **Fixed:** programs crashed after writing a movie. FreeBSD before 15.2 starts child processes on a 4 KiB heap block and overruns it when many libraries are loaded (https://bugs.freebsd.org/295991). `src/freebsd/spawn_stack.c` supplies a larger stack. Drop it when 15.1 and 14.5 are gone. Blood itself and `blood-tools` load too few libraries to be affected.
- Tests on 15.1 (`blood test src`, after `strip-pkg-tests.sh` as Bloodshot's own setup does): 1,896 of 1,928 pass.
  - 6 failures (ProRes 4444 and the video tests that use it) need FFmpeg's `zscale` filter. FreeBSD's `ffmpeg` package is built without it (the `ZIMG` option). Transparent WebM and 10-bit HEVC/AV1 need it too.
  - About 20 are ray-tracer checks on glass, photons and history. Upstream's Linux CI doesn't run them, so we don't know whether Linux passes.
  - The rest are unexplained: fonts, particles, canvas limits, LUT checks and the self-updater's file modes (a package doesn't use that).
- Not run: the project editor, the window, a real GPU, hardware encoding.

To build:

- Packages: `ffmpeg cairo fribidi harfbuzz icu libexif libGLU shaderc png fontconfig mesa-dri vulkan-loader wayland libxkbcommon noto-basic`, and `wgpu-native` (from the `latest` branch; quarterly lacks it).
- Change `<webgpu/` to `<wgpu-native/` in `src/linux`, `src/vendor` and `pkg/ui/linux`.
- In `scripts/fonts-linux.conf`, use `/usr/local/etc/fonts/fonts.conf`.
- `BLOOD_CC=/usr/local/bin/clang21 BLOOD_TOOLCHAIN=local blood build bloodshot.cli.main -o bloodshot`
- `renameat2` exists on 15.1; 14.5 is unchecked.
