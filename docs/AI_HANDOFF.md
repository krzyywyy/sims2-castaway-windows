# Castaway Windows accessibility handoff

The project builds a Windows x64 application from a local PAL copy of The Sims 2 Castaway. `ps2-native-recomp` statically recompiles the PAL executable, which supplies the game logic. This repository handles Windows integration, game state inspection, keyboard controls, accessibility, building, and local installation. A standard launch uses the prepared `Data` directory under `Gra Windows`. The locally imported game code implements the gameplay mechanics.

## Source and local files

| Path | Purpose |
| --- | --- |
| `castaway.py`, `Build.cmd`, `Launch.cmd` | Set up dependencies, build, install, launch, and smoke-test the application. |
| `native/` | C++ code for accessibility, the Windows interface, and integration with the supported PAL revision. |
| `patches/` | Ordered patches for a pinned revision of `ps2-native-recomp`. |
| `localization/messages.json` | Project message translations keyed by the Polish source strings. |
| `docs/Help.html` | English player guide. The installer copies it next to the executable. |
| `accessibility/` | Legacy .NET tool for inspecting PPM screenshots. The main accessibility code is in `native/`. |
| `diagnostics/` | Source and scenarios for the local diagnostic tools. Paths in `diagnostics/work/` mirror paths under `.work/`. [Diagnostics guide](../diagnostics/README.md) |
| `Gra Windows/Data/` | Data imported on the build machine. The `layer0` subdirectory includes `SLES_549.03`, `DEFAULT.NGH`, and the `DATA` archives. |
| `Gra Windows/Saves/` | Local player saves, keyboard settings, quick states, and logs. Test with copies or separate saves. |
| `.work/` | Local upstream checkout, tools, intermediate files, diagnostic data, tests, and generated game artifacts. |

The source archive is for working on the project code. The disc image, original archives, PAL boot executable, code generated from that executable, VU program recordings, Windows client, and player saves use local working paths. Preserve upstream references and required distribution notices. Before sharing the repository, review all tracked files, including hidden files and the diagnostics directories.

## Build from a fresh checkout

On Windows x64, make Python 3.11 or later, Git, and `curl.exe` available on `PATH`. The first build needs internet access. The build can use CMake and Ninja from `PATH`, the Visual Studio installation, or the versions downloaded by the script. `castaway.py` pins the tool versions and archive SHA-256 checksums. A standard build downloads llvm-mingw, SDL2, wgpu-native, DirectX Shader Compiler, and Prism. Building `accessibility/Castaway.Ocr.csproj` separately requires the .NET 10 SDK.

For the first build, use your own disc image of the European **SLES-54903, revision 1.01** release. `read_iso_program()` requires a `BOOT2` entry for `SLES_549.03` and checks the executable size and SHA-256. The expected boot executable hash is `590ba37633cc1deee502e6e8269d10a30bf345c2ff7ec0ca5e92840b894151bd`. Verify any other revision separately before adapting hooks and structure layouts.

```powershell
python -X utf8 castaway.py build --iso 'D:\Images\Castaway-PAL.iso'
```

`Build.cmd` forwards extra arguments to the same subcommand. Without `--iso`, the script uses a prepared `Gra Windows/Data` directory with a manifest. If that directory is unavailable, the script requires exactly one `*.iso` in the project directory. `--jobs` sets build parallelism. Start with `--jobs 2` if the build runs short of memory.

### Build sequence

1. Check out `ps2-native-recomp` at revision `2a1cbfe7c355d5a3d6830810879b399868d760c1` and apply the patches in filename order. Keep changes in `patches/` so you can recreate the checkout under `.work/`.
2. Validate the disc image or prepared data, download dependencies, and build `eerecomp.exe`.
3. Generate C++ from the local PAL executable into `.work/generated-pal/`. `native/entries.txt` lists extra entry points and `native/probes.txt` lists instrumentation points. The `.input` stamp includes hashes of the executable, generator, and both lists.
4. Optionally process local VU recordings with `vurecomp`. The script skips this step when both `.work/vu-recordings/vu1/` and `.work/vu-recordings/vu0/` are empty. A full playthrough without previously generated VU tables still needs separate verification. The upstream documentation covers collecting those inputs locally. [VU documentation at the pinned revision](https://github.com/exoteric33/ps2-native-recomp/blob/2a1cbfe7c355d5a3d6830810879b399868d760c1/docs/vu0-native.md)
5. Generate `castaway_messages.inc` from JSON, configure CMake with `PS2_GENERATED` and `CASTAWAY_ACCESSIBILITY_DIR`, and build `ps2run.exe`.
6. Import and verify the disc data in `Gra Windows/Data`. Copy the DLLs, dependency licenses, and HTML guide, then install `The Sims 2 - Bezludna Wyspa.exe`.

After building, start NVDA and run `Launch.cmd` or `python -X utf8 castaway.py play`. The executable finds libraries and data relative to its own location. The window title starts in English and switches to the selected game language after a valid language ID becomes available.

## Runtime architecture

### Game state and controls

- `native/pal_memory.hpp` checks PAL memory accesses and converts UTF-16 game text to UTF-8. Addresses and offsets in `native/ui.cpp` and `native/world.cpp` are specific to the supported revision. Check pointer validity during startup, loading, and location changes.
- `native/ui.cpp` identifies the current screen using hooks and game data. `observe()` collects text and state, `read()` handles an explicit F6 read, `announcement()` publishes focus changes, and `menu_key()` and related functions implement screen-specific controls. It covers the main menu, Sim and crew creation, pause, plans, inventory, dialogs, the map, cooking, and credits.
- `native/world.cpp` discovers targets, reads action availability, and updates target selection and navigation. `ScanScope::location` lets the user browse the current area. `ScanScope::interaction` helps find targets within reach. E opens the selected object's action list. Availability depends on the active Sim and the game state. Area changes, targets disappearing, and menu transitions can invalidate the selection.
- Key entry points in `world.cpp` include `step()`, `refresh()`, `command()`, `interaction_key()`, `poll_announcement()`, and `steer_pad()`. The hooks perform game memory reads and function calls on the simulation thread. Synchronization such as `scanner.mutex` protects state shared with SDL events. Preserve the order in which the code publishes events and checks target validity.
- Placement in `native/ui.cpp` and `native/world.cpp` considers object size and orientation, the game validator's result, passages, and hut interiors. `hut_recipes.hpp` stores part IDs and relative positions for identifying grouped huts. Home searches for available tiles. Page Up and Page Down select an area and can narrow the search to a particular interior.

### Speech, localization, and UI rendering

- `native/accessibility.cpp` opens the `NVDA` backend through Prism. `speak()` sends messages through `prism_backend_output()`, suppresses consecutive identical text, and checks the foreground window and active Windows desktop. F7 repeats the last announcement without applying duplicate suppression. When speech is missing, compare the menu focus, the text passed to `speak()`, and Prism's return status.
- `native/locale.cpp` selects one of 13 languages using the language ID supplied by the game. The window title retains the last valid language when the ID is temporarily unavailable. The active menu uses game labels and translated project messages. For a new entry in `localization/messages.json`, use the Polish source text as the key, provide 12 nonempty translations, and preserve formatting placeholders.
- `native/pc_display.cpp` and `native/pc_keycaps.cpp` handle PC interface text, user-assigned keys, and button label substitution. When changing a shortcut, check the key mapping, in-game label, NVDA announcement, window title, and help text.
- `patches/12-localized-window-title.patch` compares the assembled title before calling `SDL_SetWindowTitle()`. Preserve this comparison in title changes. Windows exposes the title to NVDA as the window name.

## Patch map

| Patch | Scope |
| --- | --- |
| `01-accessibility` | Module integration, Prism, game state hooks, and host integration. |
| `02-stable-window-title`, `12-localized-window-title` | Stable window title and updates after language selection. |
| `03-windows-game-folder` | Standard launch from the client directory with `Data` and `Saves`. |
| `04-keyboard-interface` | Keyboard input and contextual prompts. |
| `05-direct-audio` | Audio at the original rate, graphics initialization, localization, and PC key labels. |
| `06-interaction-menu` | Action menu shown within reach of an object. |
| `07-responsive-input` | Input handling, window loop timing, and audio buffer recovery after gaps. |
| `08-scanner-categories` | Keyboard controls for switching scanner categories. |
| `09-placement-confirmation`, `10-placement-shelters` | Placement confirmation and selection of hut interiors. |
| `11-independent-save-slots` | Separate saves, alias checks, save-state version handling, and the `ps2savetest` test suite. |

The current host code comes from the full patch series. Review later patches as well when changing window behavior or controls. Write each patch against the state left by preceding patches and verify that the full sequence applies to a clean checkout.

## Diagnostics and verification

To check a prepared build, run `python -X utf8 castaway.py smoke --frames 900`. The test runs the client in the background and checks `.work/test/castaway.log` to confirm that it reached the frame limit. It uses a separate working directory and separate save files. The smoke test checks startup, local installation, and execution progress. Use the scenarios below to test NVDA and gameplay.

For the handoff, all 12 patches applied to the pinned upstream commit. The resulting tracked files matched the corresponding files in the local patched checkout. An existing local build passed `python -X utf8 castaway.py smoke --frames 300`, and the local `ps2savetest` passed all 94 checks. A clean build from scratch, a full NVDA playthrough, and operation without the previous VU recordings still need verification using local game data.

```powershell
cmake --build .work/native-build --target ps2savetest
& .\.work\native-build\ps2savetest.exe .\.work\save-test
```

For the save-slot test, use the same CMake executable that configured the current build directory. The expected result is `save files: 94 of 94 checks passed, 0 failed`. In the UI, also create two distinguishable saves and verify that both load after restarting. The default paths are `Saves/zapis.dat` and `Saves/zapis-2.dat`. Quick states from F5 and F8 use a separate `Saves/states` directory.

| Area | Acceptance test |
| --- | --- |
| Startup and window title | Listen to the window name in NVDA when the game gains focus. Change the language, switch to the desktop, then focus the game again. The accessible title includes the game name and shortcuts. |
| Menus and messages | Use the arrow keys to navigate quickly through language selection, the main menu, pause, plans, inventory, and tutorial messages. F6 should read the current screen and F7 should repeat the last announcement. |
| Character creation and progression | Enter first and last names, change appearance, and choose a crew member. Once on the island, use F4 to check needs. Test collections, goals, the map, and travel to another area. |
| Scanner and interaction | Load a save, switch categories with Ctrl plus Page Up or Page Down, and cycle targets with the Page keys alone. Check a sleeping mat removed from inventory, a distant target, and a new passage. Test Home, End with W, Delete, and E. Near an exit, test interacting with a neighboring object and traveling through the exit as separate actions. |
| Placement | Place a hut from several starting positions, then place a bed and a table in a selected interior. Test Home, switching areas, rotation, Enter, the occupied tile announcement, and keeping passages clear. Once the hut is built, check for one hut entry in Structures and available repairs in Needs attention. |
| Recipes and endings | Check how the plan catalog distinguishes recipes from those available at a particular workstation. Test the SOS ending, the catamaran ending, and the treasure hunt separately. The player guide describes each route. [Player guide](Help.html) |
| Audio | Play for several minutes using a physical audio output. Measure response time, gaps, and changes in playback speed while moving, changing areas, and opening menus. Direct playback buffers audio and adapts the buffer to the output device and gaps in audio production. |

Record the revision, game language, save, launch mode, and actions covered for each test. Listen for speech order, completeness, and timing. Prism's return status helps confirm which messages reached the NVDA backend.

To enable focused logging, set `CASTAWAY_ACCESSIBILITY_LOG=1`, `CASTAWAY_UI_TRACE=1`, or `CASTAWAY_WORLD_TRACE=1` in PowerShell before starting the game. Use the syntax `$env:NAME = '1'`. A successful call to the NVDA backend produces `[prism] NVDA status=0` in the Prism log. UI and world traces are detailed, so also benchmark latency with standard logging settings. `PS2_HITCH_LOG` takes a threshold in milliseconds, and `PS2_AUDIO_DUMP` specifies the output path for local audio diagnostics.
