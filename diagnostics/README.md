# Diagnostic tools

`work/` contains test scripts and scenarios from development of the Windows version. It mirrors the `.work/` layout so the scripts can find source files, builds, and data at their expected paths.

In a fresh checkout, follow the [build instructions](../README.md#build-and-run) and run these commands from the repository root to restore the expected paths.

```powershell
New-Item -ItemType Directory -Force .work | Out-Null
Copy-Item -Path 'diagnostics/work/*' -Destination .work -Recurse
```

- `work/investigation/*_regression.py` covers menus and plans, window titles, save slots, the scanner, interactions near exits, and furniture placement inside shelters.
- `work/investigation/build_background_driver.py` and `background_driver.inc` build a tool that runs `.plan` scenarios in the background. The tool uses a compatible local build in `.work/native-build`.
- `work/investigation/pc_keyboard_win32.py`, `pc_wasapi.py`, and `pc_performance.py` test keyboard input, audio, and performance on Windows.
- `work/investigation/pal.py` requires `capstone`. Image analysis scripts such as `frame.py` and `snapshot_series.py` use `Pillow`. Both packages are optional for building the game.

The scripts were written for different revisions of the project. Check the arguments and set paths to your local inputs before running them. Some scenarios require a test save with a specific location, language, or game state. Win32 keyboard tests may use the active window. Start with the smoke test in the main README and use copies of save files when running scenarios that require them.
