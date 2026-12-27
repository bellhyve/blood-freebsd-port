# Bloodshot on FreeBSD 15.1 (trial, December 26, 2026)

Bloodshot `fa47898` with `bloodshot-fa47898.patch`, and Blood's `pkg/ui` snapshot with `pkg-ui.patch`.

- The CLI and both sample films build with `lang/blood`, clang 21 and packages.
- Stills are right. `copper_relay` (150 frames, sound) and `celadon` (120 frames) render to complete MP4 files on Mesa's software Vulkan.
- **Open:** after a movie is written, the program crashes in `ui_gpu_destroy`, when `wgpuShaderModuleRelease` frees the module. It is the same address every time. Stills don't crash, and neither does opening and closing the GPU alone.
- Not run: the test suite, the project editor, the window, a real GPU, hardware encoding.

To build:

- Packages: `ffmpeg cairo fribidi harfbuzz icu libexif libGLU shaderc png fontconfig mesa-dri vulkan-loader wayland libxkbcommon noto-basic`, and `wgpu-native` (from the `latest` branch; quarterly lacks it).
- Change `<webgpu/` to `<wgpu-native/` in `src/linux`, `src/vendor` and `pkg/ui/linux`.
- In `scripts/fonts-linux.conf`, use `/usr/local/etc/fonts/fonts.conf`.
- `BLOOD_CC=/usr/local/bin/clang21 BLOOD_TOOLCHAIN=local blood build bloodshot.cli.main -o bloodshot`
- `renameat2` exists on 15.1; 14.5 is unchecked.
