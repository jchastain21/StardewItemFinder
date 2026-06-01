# Stardew Item Finder

Stardew Item Finder is a read only helper app for finding items inside a Stardew Valley save file.

It can search vanilla and modded saves, show where matching items are stored, display chest colors, and show item icons for supported vanilla items.

## Features

* Search Stardew Valley save files by item name
* Exact item name mode
* Contains search mode
* Shows item quantity, item ID, item type, and location
* Shows chest color when available
* Shows rough area names instead of raw coordinates
* Supports modded saves and modded items
* Uses placeholder icons for unsupported or modded item icons
* Extracts needed vanilla icon sheets from the local Stardew install
* Does not edit or write to the save file

## Requirements

* Windows
* Python 3
* Stardew Valley installed locally
* Pillow Python package

Install Python requirements with:

```bash
pip install -r requirements.txt
```

## Included helper files

This project includes an `xnbcli` folder used to extract only the vanilla sprite sheets needed for icons.

The app uses the player's local Stardew Valley installation. It does not ship Stardew Valley game assets.

## App data location

The app stores its config and extracted icon cache here:

```text
%APPDATA%\StardewItemFinder
```

That folder may contain:

```text
config.txt
assets/
```

`config.txt` stores the detected or selected Stardew Valley install folder.

`assets/` stores extracted icon sheets used by the app.

If icons ever look wrong after a Stardew update, delete the `assets` folder and restart the app so the icon sheets can be rebuilt.

## How to use

1. Open the app.
2. If Stardew Valley is not found automatically, click `Select Stardew EXE`.
3. Click `Open Save File`.
4. Choose the main save file inside your Stardew save folder.
5. Search for an item name.

Do not select `SaveGameInfo`. Select the save file with the same name as the folder.

## Modded saves

Modded saves are supported as long as the item data is stored in the save file in a readable format.

Modded item names and IDs can be searched and displayed.

Modded item icons usually use the placeholder icon unless support for that mod's assets is added later.

## Safety

This app only reads the selected save file.

It does not edit, overwrite, or save changes to the Stardew save.

## Third party tools

This app includes `xnbcli` as a bundled helper for extracting the small set of Stardew Valley XNB files needed for item icons.

xnbcli is created by LeonBlade and is available here:

https://github.com/LeonBlade/xnbcli

xnbcli is used only to extract icon sheets from the user's local Stardew Valley installation. This app does not include Stardew Valley game assets.