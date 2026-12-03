# The Sims 2: Castaway accessibility for Windows

This project brings keyboard controls and NVDA support through Prism to a Windows x64 recompilation of *The Sims 2: Castaway*. It adds a location-wide object scanner, guided movement, a keyboard-driven action menu, announcements in the Sim creator and game menus, accessible crafting and construction, and two independent save slots.

To build it, use your own PS2 PAL disc image of release `SLES-54903`, version 1.01. The build script statically recompiles the executable from the image and imports its assets into `Gra Windows/Data`. The built program runs from that local installation. This repository provides the project code, patches, message translations, and documentation. [Pinned ps2-native-recomp revision](https://github.com/exoteric33/ps2-native-recomp/tree/2a1cbfe7c355d5a3d6830810879b399868d760c1)

The developer guide covers the source layout, dependencies, build process, and verification. The player guide covers controls, survival, crafting, travel, and endings. [Technical handoff](docs/AI_HANDOFF.md) · [Player guide](docs/Help.html)

## Build and run

You need Windows x64, Python 3.11 or later, Git, the Windows `curl.exe` tool, internet access to download dependencies, and a local PAL disc image. The build looks for CMake and Ninja on `PATH` or in Visual Studio and can download them when needed. Dependency versions and checksums are in `castaway.py`. The optional legacy project in `accessibility/` requires the .NET 10 SDK.

```powershell
.\Build.cmd --iso "D:\Games\Castaway-PAL.iso"
```

Replace the example path with the path to your disc image. After the first build, `Build.cmd` can use the verified data in `Gra Windows/Data` without the `--iso` argument.

Start NVDA, then run `Launch.cmd`. To start directly, open the executable installed at `Gra Windows/The Sims 2 - Bezludna Wyspa.exe`. The build places `Help.html` beside the program.

This smoke test checks that an existing build starts in the background. It uses a separate test save.

```powershell
python -X utf8 castaway.py smoke
```

The modules in `native/` read game state and messages and pass text to NVDA. The changes to the Windows host and keyboard handling are in `patches/`. [Third-party notices](docs/THIRD_PARTY_NOTICES.md)

## Start a game

On the language screen, use Up and Down to choose a language, F6 to hear the current selection, and Enter to confirm. At the title screen, press Escape to open the main menu. Use Up and Down to browse its options.

| Key | Action |
| --- | --- |
| F1 | Open the Windows settings menu or resume the game. |
| Shift + F1 | Hear shortcuts for the current screen. |
| F3 | Refresh the scanner for the current location. |
| F4 | Hear the location, time, rainfall, unlocked needs for the active Sim, and action queue. |
| F5 / F8 | Save or load a quick save. |
| F6 | Hear the current screen or all actions in the open action menu. In the Windows settings menu, repeat the current announcement. |
| F7 | Repeat the last NVDA announcement. |
| Page Up / Page Down | Select the previous or next scanner target. |
| Ctrl + Page Up / Ctrl + Page Down | Change scanner category. |
| Home | Walk to the selected target. Manual movement cancels the walk. In placement mode, search for a valid tile. |
| End | Lock the camera onto the target. Hold W for guided movement. Press End again to release the lock. |
| Delete | Move the Sim to an open tile within reach of the selected target. |
| Ctrl + Delete | Try another open tile near the same target. |
| E / F10 | Open the action menu for a target within reach. |
| Arrow keys | Move through menus. |
| Enter / Space | Confirm the selected menu option. Cooking has its own controls. |
| Escape | Open pause or go back from the current menu. |
| I | Open quick inventory. In the cooking ingredient list, remove an ingredient. |
| Tab / Shift + Tab | Change tabs in inventory and collections or switch islands on the map. |
| Z | Show details or available options where the current screen supports it. |
| F | Hold to speed up time during play. Tap to rotate the held object in placement mode. |
| Q / R | Switch the active Sim when several are available. |
| W, A, S, D | Move your Sim or move the placement cursor. |
| U, J, K, L | Move the camera. |

To change movement, confirmation, and other bindings, press F1 and select **Change keys**. NVDA announces the current bindings in game prompts. Regular saves are stored in `Gra Windows/Saves/zapis.dat` and `Gra Windows/Saves/zapis-2.dat`. Quick saves go in `Gra Windows/Saves/states/`, and logs go in `Gra Windows/Saves/logs/`.

To create a regular save, open the save and quit menu from the lower row of pause and choose **Save**. Use the arrows to select **Save file 1** or **Save file 2** and press Enter. The game may ask you to prepare an empty slot the first time you use it. To load a save, choose **Continue** from the main menu and select its slot.

## Scanner

During play, press Page Down to browse the entire current location. Hold Ctrl with Page Up or Page Down to switch between categories that contain targets. Distances are in tiles, and clock directions are relative to the camera.

- **Structures** groups a hut with a finished roof into one target. It also shows individual pieces such as standalone roofs and walls.
- **Needs attention** shows available construction and repair work. The scanner announces the action and guides you to the part where you can perform it.
- **Furniture and workstations** includes beds, sleeping mats, workbenches, the forge, and fire pits.
- **Plants and food** includes trees, bushes, vegetables, fruit, and prepared meals.
- **Raw materials** includes resources such as driftwood, clay, and ore deposits.
- **Sims**, **Animals**, and **Exits** have their own categories. **Objects** includes other items and hut doors that have their own actions.

Select a target, then press Home to walk to it or Delete to move within reach. Press E to open its action menu. Use the arrows to change the selection, Enter or Space to confirm, and Escape to close the menu. NVDA announces the target, selected action, and its position in the list. F6 reads the entire list.

You can also approach an object manually. When the scanner has no selected target, E uses the target identified by the game or the nearest usable object within reach. The menu shows actions currently available to your Sim, such as **Sleep** at a bed.

When the game provides a count, a plant’s action menu announces how much remains. Gathering announces the quantity collected and the remaining supply. Mining ore, sand, or clay announces the quantity added to inventory. NVDA also reads the need icon when the game uses it to signal that an action stopped.

NVDA announces the result after you try to pick up a hieroglyph or the Llama Crown. If it says **Could not pick it up**, press Ctrl + Delete and select the pickup action again.

Find available ways out of the location under **Exits**. Once you are within reach, press E and select **Travel**. NVDA announces the new location after it loads.

Repair the forge at **Pier Beach** to unlock the exit to **Crystal Island**. Select the destination under **Exits**, press Home or Delete, and choose **Travel** when you are within reach.

You can reach **Tidal Pool** the same way from **North Volcano Beach**. To collect its map fragment, approach the **Ceremonial Platform** in **Ancient Theater** and choose **Explore**. After a successful jump, the game moves your Sim to Tidal Pool and NVDA announces the fragment.

## Screen reading and gameplay

NVDA announces selections in the Sim and crew creator, pause menu, plan categories, and inventory. It also reads tutorial messages, dialog buttons, and the selected destination on the map. The scanner, settings menu, window title, and accessibility announcements follow the selected game language. All 13 languages of the PAL release are supported. Prism delivers speech and braille through NVDA. [Prism project](https://github.com/ethindp/prism)

F6 reads the current menu or game message. During direct control, it reads your Sim’s status when no menu or message is open. Control prompts name keyboard inputs, and save messages refer to files.

Music, effects, and voices play at their original speed. The game prepares graphics programs at startup and maintains a separate audio queue. Playback latency also depends on the Windows audio device and driver.

### Create a Sim and crew

When prompted for a first or last name, type it with the keyboard. Press Enter to confirm, Backspace to erase a character, or Escape to go back. NVDA reads the entered letters as field contents.

On the gender row, use Left and Right to choose a value, then press Enter. NVDA announces the confirmed value. In the body appearance menu, use Left and Right to adjust skin tone or body shape. NVDA gives a description and the option number.

In the torso and head customization menus, use Up and Down to select a feature and Left and Right to change it. NVDA announces the value as a percentage. In the appearance grid, NVDA announces the category and option number and reads descriptions of hair, facial hair, clothing, and accessories. The arrows move through the grid, Enter confirms the selected item, and Escape returns to the category. Choose the option for no item to leave out a piece of clothing or an accessory.

At the crew selection screen, NVDA reads the selected Sim’s name and position in the list. Use Left and Right to select a Sim and Enter to confirm. The game asks you to confirm the Sim and whether to save before starting. When a new game begins, NVDA describes the opening scene on the sailboat and announces the first location.

### Browse pause, settings, and the map

In pause, Up and Down switch rows of icons. In **Goals**, Left and Right turn pages. NVDA reads the objective text and completion markers.

In **Personal Info**, open the **Relationships** tab to hear names, relationship status, and relationship values. In **Collections**, use Tab and Shift + Tab to switch between hieroglyphs and the treasure map. NVDA reports the number of fragments collected and, after completion, F6 reads the collection description.

In **Game Options**, F6 reads all volume levels. Use Up and Down to select a slider and Left and Right to change its value. NVDA announces the setting name and percentage.

Open the credits from the main menu. F6 reads the current section, Page Up and Page Down move through the 20 sections, and Escape returns to the menu.

Open **Island Map** to travel to discovered locations. Page Up and Page Down browse destinations, Tab and Shift + Tab switch between discovered islands, and Enter confirms the trip. NVDA announces the destination and travel time.

### Craft, build, and place items

Open **Plans** from pause to browse recipe categories. Use the arrows to move and Enter to open a category or select a recipe. NVDA reads the required workstations, tools, skill levels, and the quantities of materials you have and need.

In placement mode, F6 reads the tile coordinates and whether the game accepts that spot. W, A, S, and D move the cursor by default. Home searches for a free tile, starting near the preview and your Sim. When placing furniture, use Page Up or Page Down to choose a finished hut interior or the entire location. Home searches the selected area, and Enter confirms the position.

If NVDA says the tile is in an exit, use Home to find another spot. A workstation already placed next to an exit remains usable through its own action menu. Use the scanner to reach it.

Open full **Inventory** from pause. The **Materials** tab lists resource amounts, and **Other Objects** lists items you can place. You can use tools from either inventory menu.

After placing an item from the full inventory, the game enters **Grab mode**. Press Escape to return through inventory and pause to gameplay. For example, approach the placed **Shaker**, open its action menu, and choose **Play Music**. F4 reads your Sim’s Fun level while playing the instrument.

### Rest, check needs, and prepare food

Press I for quick inventory. Use the arrows to change the selected slot and Tab or Shift + Tab to switch categories. NVDA announces the item name and quantity when the game provides it. To rest, select the **Sleeping Mat** and press Enter. Open its action menu and select **Sleep on Ground**. F4 reads your Sim’s Energy level while sleeping. Choose **Do Yoga** on the mat to train Body. Skill levels are under **Personal Info** in pause.

Choose **Toilet Paper** from your tools, open its action menu, and select the action to use it. F4 reads Bladder and the other unlocked needs. You can pick up the **Conch Shell** at **West Beach**. The scanner identifies it as a held object. Use the action to blow the shell to raise Fun.

When spear fishing, NVDA announces fish jumps. Select the stab action at a school of fish to prepare a strike at the next opportunity. When using a fishing pole, select the fishing action. After casting, press E for actions to prepare or cancel reeling. You can also press Space after the bite announcement to reel in manually. NVDA announces the result.

At a lit fire pit, select the meal preparation action. Space opens the ingredient list or adds the selected ingredient. In **Selected ingredients**, press Enter to confirm. When the meal is ready, select **Food** and choose **Eat** or **Drink**. If your Sim is still holding the dish, choose **Drop**. F4 reads your Sim’s Hunger level.

## Signal for rescue

1. Collect the **Airplane Radio** at **Airplane Jungle** and the **Transmitter** at **South River Jungle**. Select **Put in Inventory** on each.
2. In **Temple Interior**, select **Explore** at the **Hidden Stairway** to reach **Volcano Summit**.
3. At the summit, open full inventory from pause and select the **Airplane Radio** under **Other Objects**. Press Home to find a free tile and Enter to place the radio.
4. Return to gameplay and select **Repair Transmitter** from the radio’s action menu. Once repaired, select **Send SOS**. NVDA reads the rescue message. Choose **Yes** to return to the island or **No** to watch the credits.

## Leave by catamaran

1. Repair the forge and craft a **Metal Axe**. Gather sandalwood at **Volcano Overlook**. The tested route goes through **Hot Spring** and **North Volcano Jungle** to **North Volcano Beach**.
2. At **Ancient Pier**, select **Craft Catamaran**. NVDA reads the Body requirement and the quantities of softwood, hardwood, sandalwood, cotton, and rope. When available, press Enter to start building.
3. Approach the completed catamaran and select **Escape Island**. NVDA reads the ending message and the option to return to the island.

## Find Beard Beard’s treasure

1. Collect the nine map fragments and use a **Crafting Bench**. Select **Beard Beard’s Treasure Map** in the recreation plans and craft it when you meet the requirements.
2. At **West Beach**, inspect the **Strange Rock**. When the **Beach Tunnel** appears, select **Explore**.
3. In **Pirates Cove**, select **Beard Beard’s Treasure Chest**. Use Home to walk there, or press End and hold W to follow the guided route around a drop. You can also use Delete to reach the chest. Once within reach, select **Open** to receive the sword and pirate outfit.
