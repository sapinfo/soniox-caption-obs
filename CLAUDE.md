# CLAUDE.md - Soniox Captions OBS Plugin

## Project Overview
OBS Studio plugin providing real-time speech-to-text captions using Soniox API.
Single-file C++ plugin (`src/plugin-main.cpp`) with WebSocket streaming.

## Tech Stack
- **Language**: C++17
- **Build**: CMake 3.28+ / Xcode (macOS) / VS 2022 (Windows) / Ninja (Linux)
- **OBS SDK**: 31.1.1 (via buildspec.json auto-download)
- **Dependencies**: IXWebSocket v13.0.0 (WebSocket), nlohmann/json v3.11.3, TLS: mbedTLS from obs-deps (Windows static / macOS `@rpath` dylib shipped inside OBS.app) / distro OpenSSL (Linux)
- **Platforms**: macOS (arm64 + x86_64), Windows (x64), Ubuntu (x86_64)

## Build Commands
```bash
# macOS local build
cmake --preset macos
cmake --build --preset macos

# Install to OBS
cp -R build_macos/RelWithDebInfo/soniox-caption-obs.plugin \
  ~/Library/Application\ Support/obs-studio/plugins/

# After a version bump or CMakeLists change, re-run `cmake --preset macos` (build alone keeps the old version).
# After an Xcode/SDK update, configure fails with "non-existent path ... MacOSXxx.sdk": use
#   cmake --preset macos --fresh
# and check its exit code — a later build can still "succeed" from the stale project.

# Clean rebuild (after adding/removing source files)
rm -rf build_macos && cmake --preset macos

# Windows local build (VS 2026): CMakeUserPresets.json (gitignored) inherits windows-x64
# with generator "Visual Studio 18 2026" + SDK 10.0.26100.0. Use VS-bundled cmake.exe.
cmake --preset windows-x64-local
cmake --build --preset windows-x64-local
# Install: copy build_x64/RelWithDebInfo/soniox-caption-obs.dll to
#   C:\ProgramData\obs-studio\plugins\soniox-caption-obs\bin\64bit\  (OBS must be closed)

# Release (manual — GitHub Actions is disabled)
# 1. bump version in buildspec.json, build locally on each platform
# 2. Windows zip: cmake --install build_x64 --prefix <stage> --config RelWithDebInfo,
#    drop the .pdb, zip <stage>/soniox-caption-obs with forward-slash paths (Python zipfile —
#    PS 5.1 Compress-Archive/.NET Framework write backslash entry names)
#    -> soniox-caption-obs-x.x.x-windows-x64.zip
# 3. git tag x.x.x && git push origin x.x.x
# 4. gh release create x.x.x <zip> ... ; add macOS assets later with gh release upload
```

## CI/CD
- **GitHub Actions is disabled for the whole repository** (owner's decision, 2026-12-27; repo Settings → Actions). The workflow files under `.github/` do not run — don't re-enable without asking
- **Release**: built locally and published by hand, see the release steps above
- macOS packages are not signed with a Developer ID; users open them via System Settings → Privacy & Security
- Intel package: `cmake --preset macos -B <other dir> -DCMAKE_OSX_ARCHITECTURES=x86_64 -DPLUGIN_BUILD_NUMBER=<same as arm64>`; `cmake --install <build dir> --config RelWithDebInfo --prefix <stage>` creates the `.pkg`

## Key Architecture Decisions
- Single source file (`plugin-main.cpp`) - all plugin logic in one file
- Uses OBS built-in text source (`text_ft2_source_v2` / `text_gdiplus`) for rendering
- Button toggle: use `obs_property_set_description()` in callback (RefreshProperties doesn't re-call get_properties)
- Auth: API key goes in the `Authorization: Bearer` header of the WebSocket upgrade (`configure_auth`), never in the start message — Soniox refuses `api_key` in the start message from 2027-01-15, so every release ≤0.1.9 stops working then. Model `stt-rt-v6` (v5 is removed 2027-02-01)
- IXWebSocket must stay ≥ v13: older versions keep unsent audio across a reconnect and send it before the config message, so the server rejects the new session (reproduced with v11.4.5)
- WebSocket ping every 15s (`PING_INTERVAL_SEC`) detects silently dead connections (15-30s). Don't lower it to 5s: healthy Soniox connections were measured with pongs up to 7.5s late that then recovered, and 5s dropped captions in E2E
- `obs_module_post_load` creates and releases one ft2 text source (macOS/Linux). OBS's text-freetype2 builds its global font list lazily and without a lock; with no font cache, adding our source while the preview draws spacing-helper labels crashed OBS (2 of 4 fresh profiles, 0 of 12 with the warm-up)
- Audio: OBS float32 48kHz -> int16 16kHz downsampled -> WebSocket binary to Soniox
- Font: `obs_properties_add_font()` for system font dialog (face/style/size in one `obs_data_t` object)
- Text style properties passed through to internal text source (`color1/2`, `outline`, `drop_shadow`, `custom_width`, `word_wrap` for ft2; `color`, `extents`, `outline` for gdiplus)
- Endpoint delay: Soniox `max_endpoint_delay_ms` (500-3000ms, default **500** in this plugin). Lower = faster caption finalize after speech pause. Below 500ms requires manual `{"type":"finalize"}` message — Soniox does not expose silence threshold or VAD sensitivity (semantic endpointing only)
- Display mode: 3-mode toggle (`original` / `translation` / `both`). "Both" uses two independent private text sources (`text_source` for original, `text_source_trans` for translation), rendered stacked vertically via `gs_matrix_translate3f` in `video_render`
- Translation committed protection: on `<end>` token, translation text is held for 1.5s (`committed_protect_until` via `std::chrono::steady_clock`) while partial updates from next utterance are ignored — prevents flickering (pattern borrowed from ELSTTv2 overlay). Translation suppressed during protection is kept in `pending_trans` and flushed by the tick thread on expiry — otherwise short back-to-back utterances lose their translation entirely
- Soniox token order (verified): final translation tokens arrive ~10-40ms after the source finals and **before** `<end>`
- Threading: `control_mutex` serializes start/stop/test/update/destroy (UI vs hotkey thread). WS callbacks read only the `session` snapshot taken at start — never `settings` strings. `display_mode` is atomic for the render thread; text style behind `style_mutex`. Stop order: remove audio callback → join tick thread → stop websocket
- Tick thread (per session, 250ms): sends `{"type":"keepalive"}` when no audio sent for 5s (Soniox closes with 408 after 20s without audio/keepalive) and clears captions after `caption_hold_ms` (default 4000) following `<end>`
- Soniox `error_message` with a non-retryable code (400/401/402/403…) disables IXWebSocket auto-reconnect and keeps the error text on screen. Retryable codes per Soniox docs (408/413/429/500/503) leave auto-reconnect on — 413 = max session duration, so long streams must reconnect
- Audio gap during speech (muted source / stopped media → no audio callbacks): Soniox can't endpoint without audio, so the tick thread sends one `{"type":"finalize"}` after 1s gap while an utterance is open. Response ends with a `<fin>` token, handled like `<end>`. Soniox warns against frequent finalize (disconnects) — keep it once per gap
- Never call `ix::WebSocket::stop()` from its own callback (self-join → abort). Use non-blocking `close()` instead (test connection does this)
- Windows `text_gdiplus` with extents uses `extents_cx/cy` as the exact source size (no auto height) — `extents_cy=0` renders nothing. Plugin uses a fixed 3-line box (`font_size * 1.4 * 3`)
- Windows TLS uses obs-deps static mbedTLS (+ `bcrypt`) so the DLL depends only on OBS/system DLLs — linking OpenSSL would require shipping libssl/libcrypto DLLs
- macOS TLS uses obs-deps mbedTLS (`@rpath/libmbedtls.dylib`, resolved from OBS.app/Contents/Frameworks). Releases ≤0.1.7 linked Homebrew `/opt/homebrew/opt/openssl@3` and could not load on Macs without it. IXWebSocket's mbedTLS `SYSTEM` CA loading is Windows-only, so the plugin exports keychain anchors (`SecTrustCopyAnchorCertificates` → `SecItemExport` PEM) and passes them as an in-memory CA (`configure_tls`)
- Built against OBS SDK 31.1.1 (upstream obs-plugintemplate's latest); verified loading and working in OBS 33.0.0
- Soniox translation tokens arrive in sentence-sized chunks (not word-by-word like STT). Client-side typing effects don't work well — committed protection is the better UX approach
- Test connection: sends the real config + 0.1s of silence + end-of-stream; `finished` = key and config valid, `error_message` = shown on screen. The silence is required (no audio at all returns 400 "No audio received"). Uses a separate `test_websocket`; ignored while captioning

## Important Conventions
- Version in `buildspec.json` (single source of truth)
- Commit messages: imperative mood, explain "why" not "what"
- GitHub repo: `sapinfo/soniox-caption-obs`
- **Remove the plugin from OBS once all testing is done.** The owner (David) does not use this plugin himself, so it must not stay installed in his OBS (macOS: `~/Library/Application Support/obs-studio/plugins/soniox-caption-obs.plugin`, Windows: `C:\ProgramData\obs-studio\plugins\soniox-caption-obs`). Quit OBS first, move only this plugin to the Trash, leave other plugins alone. On macOS prefer the isolated OBS profile in `tools/e2e/README.md`, which never installs into his OBS
- E2E testing: `tools/e2e/` (Soniox protocol probe + obs-websocket driven OBS test). API key in root `.env` (`SONIOX_API_KEY`, gitignored) — scripts read it, never print it
