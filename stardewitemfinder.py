import os
import xml.etree.ElementTree as ET
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
try:
    from PIL import Image, ImageTk
except ImportError:
    Image = None
    ImageTk = None
import shutil
import subprocess

APP_NAME = "Stardew Item Finder"
APP_VERSION = "v0.1.0"
APP_TITLE = f"{APP_NAME} {APP_VERSION}"


DEFAULT_STEAM_STARDEW_PATHS = [
    "C:\\Program Files (x86)\\Steam\\steamapps\\common\\Stardew Valley",
    "D:\\SteamLibrary\\steamapps\\common\\Stardew Valley",
]

APP_CONFIG_DIR = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")), "StardewItemFinder")
CONFIG_FILE = os.path.join(APP_CONFIG_DIR, "config.txt")

ITEM_SPRITE_SIZE = 16
ITEM_SPRITES_PER_ROW = 24
DISPLAY_ICON_SIZE = 64

TOOL_SPRITE_SIZE = 16
TOOL_SPRITES_PER_ROW = 21

WEAPON_SPRITE_SIZE = 16
WEAPON_SPRITES_PER_ROW = 8

CRAFTABLE_SPRITE_WIDTH = 16
CRAFTABLE_SPRITE_HEIGHT = 32
CRAFTABLE_SPRITES_PER_ROW = 8

TOOL_ICON_INDEX_BY_ID = {
    # Axes
    "Axe": 215,
    "CopperAxe": 222,
    "SteelAxe": 229,
    "GoldAxe": 257,
    "IridiumAxe": 264,

    # Hoes
    "Hoe": 47,
    "CopperHoe": 54,
    "SteelHoe": 61,
    "GoldHoe": 89,
    "IridiumHoe": 96,

    # Pickaxes
    "Pickaxe": 131,
    "CopperPickaxe": 138,
    "SteelPickaxe": 145,
    "GoldPickaxe": 173,
    "IridiumPickaxe": 180,

    # Watering cans
    "WateringCan": 296,
    "CopperWateringCan": 303,
    "SteelWateringCan": 310,
    "GoldWateringCan": 338,
    "IridiumWateringCan": 345,

    # Fishing rods
    "TrainingRod": 9,
    "BambooPole": 8,
    "FiberglassRod": 10,
    "IridiumRod": 11,
    "AdvancedIridiumRod": 17,

    # Pans
    "CopperPan": 12,
    "SteelPan": 18,
    "GoldPan": 19,
    "IridiumPan": 20,

    # Utility tools
    "MilkPail": 6,
    "Shears": 7,
    "ReturnScepter": 2,
}

CHEST_RGB_COLOR_NAMES = {
    (0, 0, 0): "",
    (85, 85, 255): "Blue",
    (119, 191, 255): "Light Blue",
    (0, 170, 170): "Teal",
    (0, 234, 175): "Cyan",
    (0, 170, 0): "Dark Green",
    (159, 236, 0): "Green",
    (255, 234, 18): "Yellow",
    (255, 167, 18): "Gold",
    (255, 105, 18): "Orange",
    (255, 0, 0): "Red",
    (135, 0, 35): "Dark Red",
    (255, 173, 199): "Light Pink",
    (255, 117, 195): "Pink",
    (172, 0, 198): "Magenta",
    (143, 0, 255): "Purple",
    (64, 64, 64): "Black",
    (100, 100, 100): "Dark Gray",
    (200, 200, 200): "Gray",
    (254, 254, 254): "White",
}

TARGET_XNB_ASSETS = {
    "springobjects.png": os.path.join("Content", "Maps", "springobjects.xnb"),
    "tools.png": os.path.join("Content", "TileSheets", "tools.xnb"),
    "weapons.png": os.path.join("Content", "TileSheets", "weapons.xnb"),
    "Craftables.png": os.path.join("Content", "TileSheets", "Craftables.xnb"),
}


def get_cached_asset_path(file_name):
    return os.path.join(get_asset_folder(), file_name)


def get_missing_target_assets():
    missing = []

    for output_name in TARGET_XNB_ASSETS:
        if not os.path.exists(get_cached_asset_path(output_name)):
            missing.append(output_name)

    return missing

def get_xnbcli_folder():
    return os.path.join(get_app_folder(), "xnbcli")


def get_xnbcli_packed_folder():
    return os.path.join(get_xnbcli_folder(), "packed")


def get_xnbcli_unpacked_folder():
    return os.path.join(get_xnbcli_folder(), "unpacked")


def get_xnbcli_unpack_bat_path():
    return os.path.join(get_xnbcli_folder(), "unpack.bat")


def xnbcli_is_available():
    return (
        os.path.exists(get_xnbcli_unpack_bat_path())
        and os.path.isdir(get_xnbcli_packed_folder())
        and os.path.isdir(get_xnbcli_unpacked_folder())
    )

def get_asset_folder():
    return os.path.join(APP_CONFIG_DIR, "assets")

def ensure_asset_folder():
    os.makedirs(get_asset_folder(), exist_ok=True)


def get_app_folder():
    return os.path.dirname(os.path.abspath(__file__))


def get_missing_icon_path():
    return os.path.join(get_app_folder(), "missing_128.png")

def is_valid_stardew_folder(folder_path):
    exe_path = os.path.join(folder_path, "Stardew Valley.exe")
    content_path = os.path.join(folder_path, "Content")

    return os.path.exists(exe_path) and os.path.isdir(content_path)

def ask_for_stardew_exe():
    exe_path = filedialog.askopenfilename(
        title="Select Stardew Valley.exe",
        filetypes=[
            ("Stardew Valley executable", "Stardew Valley.exe"),
            ("Executable files", "*.exe"),
            ("All files", "*.*")
        ]
    )

    if not exe_path:
        return ""

    folder_path = os.path.dirname(exe_path)

    if is_valid_stardew_folder(folder_path):
        save_stardew_folder(folder_path)
        return folder_path

    messagebox.showerror(
        "Invalid Stardew folder",
        "That does not look like a valid Stardew Valley install folder."
    )

    return ""

def read_saved_stardew_folder():
    if not os.path.exists(CONFIG_FILE):
        return ""

    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as file:
            folder_path = file.read().strip()

        if is_valid_stardew_folder(folder_path):
            return folder_path

    except OSError:
        pass

    return ""


def save_stardew_folder(folder_path):
    try:
        os.makedirs(APP_CONFIG_DIR, exist_ok=True)

        with open(CONFIG_FILE, "w", encoding="utf-8") as file:
            file.write(folder_path.strip())

        print(f"Saved Stardew folder to {CONFIG_FILE}: {folder_path}")
    except OSError as error:
        print(f"Could not save config file: {error}")


def find_default_stardew_folder():
    saved_path = read_saved_stardew_folder()

    if saved_path:
        return saved_path

    for path in DEFAULT_STEAM_STARDEW_PATHS:
        if is_valid_stardew_folder(path):
            save_stardew_folder(path)
            return path

    return ""

def safe_int(value, default=None):
    try:
        return int(float(str(value).strip()))
    except (ValueError, TypeError):
        return default


def read_color_rgb(color_node):
    if color_node is None:
        return None

    r = safe_int(child_text_any(color_node, ["R", "r"], ""))
    g = safe_int(child_text_any(color_node, ["G", "g"], ""))
    b = safe_int(child_text_any(color_node, ["B", "b"], ""))

    if r is None or g is None or b is None:
        return None

    return r, g, b


def get_chest_parent_sheet_index(chest_node):
    return safe_int(
        child_text_any(chest_node, ["ParentSheetIndex", "parentSheetIndex"], ""),
        None
    )


def get_chest_color_name(chest_node):
    color_node = first_child_named(chest_node, "playerChoiceColor")

    if color_node is None:
        color_node = first_child_named(chest_node, "tint")

    rgb = read_color_rgb(color_node)

    if rgb is None:
        return ""

    if rgb in CHEST_RGB_COLOR_NAMES:
        return CHEST_RGB_COLOR_NAMES[rgb]

    return f"RGB {rgb[0]},{rgb[1]},{rgb[2]}"

def get_chest_special_type(chest_node):
    special_type = child_text_any(
        chest_node,
        ["SpecialChestType", "specialChestType"],
        ""
    )

    if special_type:
        return special_type

    return ""


def describe_chest(chest_node):
    chest_type = get_chest_special_type(chest_node)
    color_name = get_chest_color_name(chest_node)
    item_id = get_item_id(chest_node)
    parent_sheet_index = child_text_any(
        chest_node,
        ["ParentSheetIndex", "parentSheetIndex"],
        ""
    )

    if item_id == "BigStoneChest" or parent_sheet_index == "BigStoneChest":
        chest_name = "Big Stone Chest"
    elif item_id == "232" or parent_sheet_index == "232":
        chest_name = "Stone Chest"
    elif chest_type == "BigChest":
        chest_name = "Big Chest"
    elif chest_type == "MiniShippingBin":
        chest_name = "Mini Shipping Bin"
    else:
        chest_name = get_item_name(chest_node)

        if not chest_name or chest_name == "Unknown item":
            chest_name = "Chest"

    if color_name:
        return f"{color_name} {chest_name}"

    return chest_name


def coordinate_region(location_name, coord):
    if coord is None:
        return ""

    x, y = coord

    location_lower = location_name.lower()

    # Rough Stardew Farm tile bounds. Good enough for human readable storage locations.
    if "farm" in location_lower:
        max_x = 80
        max_y = 65
    else:
        # Generic fallback for places where we do not know exact map size.
        # This still gives a rough idea instead of raw coordinates.
        max_x = 100
        max_y = 100

    x_ratio = x / max_x
    y_ratio = y / max_y

    if x_ratio < 0.33:
        horizontal = "west"
    elif x_ratio > 0.66:
        horizontal = "east"
    else:
        horizontal = "central"

    if y_ratio < 0.33:
        vertical = "north"
    elif y_ratio > 0.66:
        vertical = "south"
    else:
        vertical = "middle"

    if horizontal == "central" and vertical == "middle":
        return "central area"

    if horizontal == "central":
        return f"{vertical} central area"

    if vertical == "middle":
        return f"middle {horizontal} area"

    return f"{vertical} {horizontal} area"

def clean_tag(tag):
    if tag is None:
        return ""
    if "}" in tag:
        return tag.split("}", 1)[1]
    return tag


def clean_text(value):
    if value is None:
        return ""
    return str(value).strip()


def norm(value):
    return clean_text(value).lower()


def children_named(element, name):
    return [child for child in list(element) if clean_tag(child.tag) == name]


def first_child_named(element, name):
    for child in list(element):
        if clean_tag(child.tag) == name:
            return child
    return None


def child_text(element, name, default=""):
    child = first_child_named(element, name)
    if child is None:
        return default
    return clean_text(child.text)


def child_text_any(element, names, default=""):
    for name in names:
        value = child_text(element, name, "")
        if value:
            return value
    return default


def has_child(element, name):
    return first_child_named(element, name) is not None


def attr_type(element):
    for key, value in element.attrib.items():
        if key.endswith("type"):
            return value
    return ""


def build_parent_map(root):
    parent_map = {}
    for parent in root.iter():
        for child in list(parent):
            parent_map[child] = parent
    return parent_map


def ancestors(node, parent_map):
    result = []
    current = node
    while current in parent_map:
        current = parent_map[current]
        result.append(current)
    return result


def is_under_tag(node, parent_map, tag_name):
    for anc in ancestors(node, parent_map):
        if clean_tag(anc.tag) == tag_name:
            return True
    return False


def nearest_ancestor_with_tag(node, parent_map, tag_name):
    for anc in ancestors(node, parent_map):
        if clean_tag(anc.tag) == tag_name:
            return anc
    return None


def nearest_location_name(node, parent_map):
    for anc in ancestors(node, parent_map):
        if clean_tag(anc.tag) == "GameLocation":
            location_name = child_text_any(anc, ["name", "Name"], "")
            if location_name:
                return location_name

            location_type = attr_type(anc)
            if location_type:
                return location_type.split(".")[-1]

            return "Unknown location"

    return "Unknown location"


def parse_vector2(vector_node):
    if vector_node is None:
        return None

    x = child_text_any(vector_node, ["X", "x"], "")
    y = child_text_any(vector_node, ["Y", "y"], "")

    if x == "" or y == "":
        return None

    try:
        x_num = int(float(x))
        y_num = int(float(y))
        return x_num, y_num
    except ValueError:
        return None


def find_dictionary_key_coord_for_value_node(value_child_node, parent_map):
    value_node = parent_map.get(value_child_node)

    if value_node is None or clean_tag(value_node.tag) != "value":
        return None

    item_node = parent_map.get(value_node)

    if item_node is None or clean_tag(item_node.tag) != "item":
        return None

    key_node = first_child_named(item_node, "key")
    if key_node is None:
        return None

    vector_node = first_child_named(key_node, "Vector2")
    if vector_node is None:
        vector_node = key_node

    return parse_vector2(vector_node)


def is_probably_item_node(node):
    tag = clean_tag(node.tag)

    if tag not in ["Item", "Object", "Furniture", "Hat", "Boots", "Ring", "MeleeWeapon", "Tool"]:
        return False

    item_name = child_text_any(node, ["DisplayName", "displayName", "Name", "name"], "")
    item_id = child_text_any(node, ["ParentSheetIndex", "parentSheetIndex", "ItemId", "itemId", "QualifiedItemId", "qualifiedItemId"], "")

    if item_name or item_id:
        return True

    node_type = attr_type(node)
    if node_type and "Object" in node_type:
        return True

    return False


def get_item_name(node):
    return child_text_any(
        node,
        ["DisplayName", "displayName", "Name", "name"],
        "Unknown item"
    )


def get_item_id(node):
    return child_text_any(
        node,
        ["QualifiedItemId", "qualifiedItemId", "ItemId", "itemId", "ParentSheetIndex", "parentSheetIndex"],
        ""
    )

def is_big_craftable(node):
    value = child_text_any(
        node,
        ["bigCraftable", "BigCraftable", "isBigCraftable", "IsBigCraftable"],
        ""
    )

    return value.lower() == "true"

def get_item_kind(node):
    tag = clean_tag(node.tag)

    node_type = attr_type(node)
    if node_type:
        return node_type.split(".")[-1]

    return tag

def get_stack_count(node):
    possible_names = [
        "Stack",
        "stack",
        "stackSize",
        "StackSize",
        "quantity",
        "Quantity"
    ]

    raw = child_text_any(node, possible_names, "")

    if raw == "":
        return 1

    try:
        return max(1, int(float(raw)))
    except ValueError:
        return 1


def node_has_container_items(node):
    items_node = first_child_named(node, "items")
    if items_node is not None:
        return True

    objects_node = first_child_named(node, "objects")
    if objects_node is not None:
        return True

    return False


def nearest_container(node, parent_map):
    for anc in ancestors(node, parent_map):
        if is_probably_item_node(anc) and node_has_container_items(anc):
            return anc
    return None


def path_tags(node, parent_map):
    tags = []
    for anc in reversed(ancestors(node, parent_map)):
        tags.append(clean_tag(anc.tag))
    tags.append(clean_tag(node.tag))
    return tags


def describe_context(node, parent_map):
    tags = path_tags(node, parent_map)
    lower_tags = [t.lower() for t in tags]

    location = nearest_location_name(node, parent_map)

    if "player" in lower_tags:
        return "Player inventory"

    if "fridge" in lower_tags:
        if location != "Unknown location":
            return f"Fridge in {location}"
        return "Fridge"

    container = nearest_container(node, parent_map)
    if container is not None:
        chest_info = describe_chest(container)
        coord = find_dictionary_key_coord_for_value_node(container, parent_map)
        region = coordinate_region(location, coord)

        if region and location != "Unknown location":
            return f"{chest_info} in {location}, {region}"

        if location != "Unknown location":
            return f"{chest_info} in {location}"

        return chest_info

    coord = find_dictionary_key_coord_for_value_node(node, parent_map)
    region = coordinate_region(location, coord)

    if region and location != "Unknown location":
        return f"{location}, {region}"

    if location != "Unknown location":
        return location

    if "items" in lower_tags:
        return "Unknown item container"

    return "Unknown location"


def search_save(root, parent_map, query, exact_match=False):
    query = norm(query)
    results = []

    for node in root.iter():
        if not is_probably_item_node(node):
            continue

        name = get_item_name(node)
        item_id = get_item_id(node)
        stack = get_stack_count(node)
        item_kind = get_item_kind(node)
        big_craftable = is_big_craftable(node)

        name_normalized = norm(name)
        searchable = f"{name} {item_id}".lower()

        if exact_match:
            if name_normalized != query:
                continue
        else:
            if query not in searchable:
                continue

        context = describe_context(node, parent_map)

        results.append({
            "name": name,
            "item_id": item_id,
            "item_kind": item_kind,
            "big_craftable": big_craftable,
            "stack": stack,
            "context": context
        })

    return results

def summarize_results(results):
    if not results:
        return "No matches found.\n\nTry a shorter search or turn off exact item name.\n"

    total_stack = sum(item["stack"] for item in results)

    by_name = {}
    by_item_location = {}

    for item in results:
        name = item["name"]
        context = item["context"]
        stack = item["stack"]

        by_name.setdefault(name, 0)
        by_name[name] += stack

        key = (name, context)
        by_item_location.setdefault(key, 0)
        by_item_location[key] += stack

    lines = []
    lines.append(f"Found {total_stack} total item(s) across {len(results)} match record(s).")
    lines.append("")

    lines.append("Matched item names:")
    for name, count in sorted(by_name.items(), key=lambda pair: pair[0].lower()):
        lines.append(f"  {name}: {count}")

    lines.append("")
    lines.append("Locations:")
    for (name, context), count in sorted(
        by_item_location.items(),
        key=lambda pair: (pair[0][0].lower(), pair[0][1].lower())
    ):
        lines.append(f"  {count} {name} in {context}")

    lines.append("")
    lines.append("Raw matches:")
    for item in sorted(results, key=lambda value: (value["name"].lower(), value["context"].lower())):
        item_id_text = f", ID {item['item_id']}" if item["item_id"] else ""
        lines.append(f"  {item['name']} x{item['stack']}{item_id_text}")
        lines.append(f"    {item['context']}")

    return "\n".join(lines)

def location_sort_key(context):
    context_lower = context.lower()

    if "player inventory" in context_lower:
        group = 0
    elif " in farm" in context_lower:
        group = 1
    elif "farmhouse" in context_lower or "fridge" in context_lower:
        group = 2
    elif "island" in context_lower:
        group = 3
    else:
        group = 4

    return (group, context_lower)


def split_context_for_card(context):
    if context == "Player inventory":
        return "Player inventory", "", ""

    if " in " not in context:
        return context, "", ""

    container, rest = context.split(" in ", 1)

    if ", " in rest:
        location, region = rest.split(", ", 1)
    else:
        location = rest
        region = ""

    return container, location, region


def build_location_cards(results):
    grouped = {}

    for item in results:
        name = item["name"]
        context = item["context"]
        stack = item["stack"]
        item_id = item["item_id"]
        item_kind = item.get("item_kind", "")
        big_craftable = item.get("big_craftable", False)

        key = (name, context, item_id, item_kind, big_craftable)

        if key not in grouped:
            grouped[key] = {
                "name": name,
                "context": context,
                "item_id": item_id,
                "item_kind": item_kind,
                "big_craftable": big_craftable,
                "stack": 0
            }

        grouped[key]["stack"] += stack

    cards = list(grouped.values())

    cards.sort(
        key=lambda card: (
            location_sort_key(card["context"]),
            card["name"].lower(),
            card["stack"]
        )
    )

    return cards

def guess_save_folder():
    appdata = os.environ.get("APPDATA", "")
    if not appdata:
        return os.path.expanduser("~")

    stardew_folder = os.path.join(appdata, "StardewValley", "Saves")
    if os.path.exists(stardew_folder):
        return stardew_folder

    return os.path.expanduser("~")


class StardewItemFinderApp:
    def __init__(self, root_window):
        self.root_window = root_window
        self.root_window.title(APP_TITLE)
        icon_path = os.path.join(get_app_folder(), "missing.ico")

        if os.path.exists(icon_path):
            try:
                self.root_window.iconbitmap(icon_path)
            except tk.TclError:
                pass
        self.root_window.geometry("980x720")
        self.root_window.minsize(820, 560)

        self.bg = "#1f1f1f"
        self.panel = "#2b2b2b"
        self.panel_light = "#353535"
        self.text = "#f2e8cf"
        self.muted = "#c9bfa8"
        self.accent = "#4c1d95"
        self.entry_bg = "#151515"

        self.save_path = ""
        self.xml_root = None
        self.parent_map = None

        self.sprite_sheet = None
        self.sprite_sheets = {}
        self.icon_cache = {}

        self.game_folder = ""
        self.assets_ready = False
        self.placeholder_icon = None

        self.current_cards = []
        self.card_widgets = []
        self.card_reflow_job = None

        self.path_var = tk.StringVar(value="No save loaded")
        self.status_var = tk.StringVar(value="Ready. Open a Stardew save file to start.")
        self.search_var = tk.StringVar()
        self.exact_match_var = tk.BooleanVar(value=True)

        self.configure_theme()
        ensure_asset_folder()
        self.load_placeholder_icon()
        self.make_ui()
        self.write_intro()
        self.setup_game_folder()

    def clear_folder_contents(self, folder_path):
        os.makedirs(folder_path, exist_ok=True)
    
        for name in os.listdir(folder_path):
            path = os.path.join(folder_path, name)
    
            if os.path.isdir(path):
                shutil.rmtree(path)
            else:
                os.remove(path)

    def setup_game_folder(self):
        game_folder = find_default_stardew_folder()

        if game_folder:
            self.game_folder = game_folder
            self.ensure_icon_assets_cached()
            self.load_item_assets()

            if self.assets_ready:
                self.status_var.set("Stardew install found. Item icons loaded.")
            else:
                self.status_var.set("Stardew install found. Placeholder icons will be used for now.")

            return

        self.game_folder = ""
        self.assets_ready = False
        self.status_var.set("Stardew install not found. Placeholder icons will be used until a game path is selected.")

    def select_stardew_exe(self):
        game_folder = ask_for_stardew_exe()

        if game_folder:
            self.game_folder = game_folder
            self.ensure_icon_assets_cached()
            self.load_item_assets()

            if self.assets_ready:
                self.status_var.set("Stardew install selected. Item icons loaded.")
            else:
                self.status_var.set("Stardew install selected. Placeholder icons will be used for now.")

        else:
            self.game_folder = ""
            self.assets_ready = False
            self.status_var.set("No Stardew install selected. Placeholder icons will be used.")

    def ensure_icon_assets_cached(self):
        missing_assets = get_missing_target_assets()

        if not missing_assets:
            return

        if not self.game_folder:
            self.status_var.set("No Stardew install selected. Placeholder icons will be used.")
            return

        if not xnbcli_is_available():
            self.status_var.set("xnbcli folder missing or incomplete. Placeholder icons will be used.")
            return

        ensure_asset_folder()

        try:
            packed_folder = get_xnbcli_packed_folder()
            unpacked_folder = get_xnbcli_unpacked_folder()

            self.clear_folder_contents(packed_folder)
            self.clear_folder_contents(unpacked_folder)

            copied_any = self.copy_target_xnbs_to_xnbcli_packed(missing_assets)

            if not copied_any:
                self.status_var.set("Could not find target XNB files. Placeholder icons will be used.")
                return

            self.run_xnbcli_unpack()

            copied_assets = []

            for output_name in missing_assets:
                found_png = self.find_extracted_png(unpacked_folder, output_name)

                if found_png:
                    destination = get_cached_asset_path(output_name)
                    shutil.copy2(found_png, destination)
                    copied_assets.append(output_name)
                    print(f"Cached {output_name}: {destination}")
                else:
                    print(f"Could not find extracted PNG: {output_name}")

            if copied_assets:
                self.status_var.set(f"Extracted icon assets: {', '.join(copied_assets)}.")
            else:
                self.status_var.set("No icon assets were extracted. Placeholder icons will be used.")

        except Exception as error:
            print(f"Icon extraction failed: {error}")
            self.status_var.set("Icon extraction failed. Placeholder icons will be used.")


    def copy_target_xnbs_to_xnbcli_packed(self, missing_assets):
        copied_any = False
        packed_folder = get_xnbcli_packed_folder()

        for output_name in missing_assets:
            relative_xnb_path = TARGET_XNB_ASSETS[output_name]
            source_xnb_path = os.path.join(self.game_folder, relative_xnb_path)

            if not os.path.exists(source_xnb_path):
                print(f"Missing source XNB: {source_xnb_path}")
                continue

            destination_xnb_path = os.path.join(
                packed_folder,
                os.path.basename(relative_xnb_path)
            )

            shutil.copy2(source_xnb_path, destination_xnb_path)
            copied_any = True
            print(f"Copied {source_xnb_path} to {destination_xnb_path}")

        return copied_any


    def run_xnbcli_unpack(self):
        result = subprocess.run(
            ["cmd", "/c", get_xnbcli_unpack_bat_path()],
            cwd=get_xnbcli_folder(),
            capture_output=True,
            text=True,
            check=False
        )

        print("xnbcli stdout:")
        print(result.stdout)
        print("xnbcli stderr:")
        print(result.stderr)

        if result.returncode != 0:
            raise RuntimeError(
                "xnbcli unpack failed.\n"
                f"stdout:\n{result.stdout}\n"
                f"stderr:\n{result.stderr}"
            )

    def find_extracted_png(self, search_folder, output_name):
        target_lower = output_name.lower()

        for root, dirs, files in os.walk(search_folder):
            for file_name in files:
                if file_name.lower() == target_lower:
                    return os.path.join(root, file_name)

        return ""

    def load_item_assets(self):
        self.assets_ready = False
        self.sprite_sheet = None
        self.sprite_sheets = {}
        self.icon_cache = {}

        if Image is None or ImageTk is None:
            self.status_var.set("Pillow is not installed. Placeholder icons will be used.")
            return

        asset_files = {
            "springobjects": get_cached_asset_path("springobjects.png"),
            "tools": get_cached_asset_path("tools.png"),
            "weapons": get_cached_asset_path("weapons.png"),
            "craftables": get_cached_asset_path("Craftables.png"),
        }

        loaded = []

        for sheet_name, path in asset_files.items():
            if not os.path.exists(path):
                continue

            try:
                self.sprite_sheets[sheet_name] = Image.open(path).convert("RGBA")
                loaded.append(sheet_name)
            except Exception as error:
                print(f"Could not load {path}: {error}")

        self.sprite_sheet = self.sprite_sheets.get("springobjects")
        self.assets_ready = len(self.sprite_sheets) > 0

        if loaded:
            self.status_var.set(f"Loaded asset sheets: {', '.join(loaded)}.")
        else:
            self.status_var.set("No cached asset sheets found. Placeholder icons will be used.")


    def configure_theme(self):
        self.root_window.configure(bg=self.bg)

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "App.TFrame",
            background=self.bg
        )

        style.configure(
            "Panel.TFrame",
            background=self.panel,
            relief="flat"
        )

        style.configure(
            "Title.TLabel",
            background=self.bg,
            foreground=self.text,
            font=("Segoe UI", 22, "bold")
        )

        style.configure(
            "Subtitle.TLabel",
            background=self.bg,
            foreground=self.muted,
            font=("Segoe UI", 10)
        )

        style.configure(
            "Body.TLabel",
            background=self.panel,
            foreground=self.text,
            font=("Segoe UI", 10)
        )

        style.configure(
            "Muted.TLabel",
            background=self.panel,
            foreground=self.muted,
            font=("Segoe UI", 9)
        )

        style.configure(
            "Status.TLabel",
            background=self.bg,
            foreground=self.muted,
            font=("Segoe UI", 9)
        )

        style.configure(
            "App.TButton",
            background=self.panel_light,
            foreground=self.text,
            padding=(12, 7),
            font=("Segoe UI", 10)
        )

        style.map(
            "App.TButton",
            background=[
                ("active", "#444444"),
                ("pressed", "#555555")
            ]
        )

        style.configure(
            "Accent.TButton",
            background=self.accent,
            foreground="#f2e8cf",
            padding=(14, 7),
            font=("Segoe UI", 10, "bold")
        )

        style.map(
            "Accent.TButton",
            background=[
                ("active", "#6d28d9"),
                ("pressed", "#3b0764")
            ],
            foreground=[
                ("active", "#ffffff"),
                ("pressed", "#ffffff")
            ]
        )

        style.configure(
            "App.TCheckbutton",
            background=self.panel,
            foreground=self.text,
            font=("Segoe UI", 10)
        )

        style.map(
            "App.TCheckbutton",
            background=[
                ("active", self.panel)
            ],
            foreground=[
                ("active", self.text)
            ]
        )

    def load_placeholder_icon(self):
        icon_path = get_missing_icon_path()

        if not os.path.exists(icon_path):
            self.placeholder_icon = None
            return

        try:
            self.placeholder_icon = tk.PhotoImage(file=icon_path)
        except tk.TclError:
            self.placeholder_icon = None

    def make_ui(self):
        outer = ttk.Frame(self.root_window, style="App.TFrame", padding=18)
        outer.pack(fill=tk.BOTH, expand=True)

        header = ttk.Frame(outer, style="App.TFrame")
        header.pack(fill=tk.X, pady=(0, 14))

        title_label = ttk.Label(
            header,
            text="Stardew Item Finder",
            style="Title.TLabel"
        )
        title_label.pack(anchor="w")

        subtitle_label = ttk.Label(
            header,
            text=f"{APP_VERSION} | Find lost items in your Stardew Valley save. Read only. No save edits.",
            style="Subtitle.TLabel"
        )
        subtitle_label.pack(anchor="w", pady=(2, 0))

        file_panel = ttk.Frame(outer, style="Panel.TFrame", padding=14)
        file_panel.pack(fill=tk.X, pady=(0, 12))

        file_row = ttk.Frame(file_panel, style="Panel.TFrame")
        file_row.pack(fill=tk.X)

        open_button = ttk.Button(
            file_row,
            text="Open Save File",
            style="Accent.TButton",
            command=self.open_save_file
        )
        open_button.pack(side=tk.LEFT)

        game_button = ttk.Button(
            file_row,
            text="Select Stardew EXE",
            style="App.TButton",
            command=self.select_stardew_exe
        )
        game_button.pack(side=tk.LEFT, padx=(10, 0))

        path_label = ttk.Label(
            file_row,
            textvariable=self.path_var,
            style="Body.TLabel",
            anchor="w"
        )
        path_label.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(14, 0))

        hint_label = ttk.Label(
            file_panel,
            text="Pick the main save file inside your farmer folder. Do not pick SaveGameInfo.",
            style="Muted.TLabel"
        )
        hint_label.pack(anchor="w", pady=(10, 0))

        search_panel = ttk.Frame(outer, style="Panel.TFrame", padding=14)
        search_panel.pack(fill=tk.X, pady=(0, 12))

        search_label = tk.Label(
            search_panel,
            text="Item search",
            bg=self.panel,
            fg=self.text,
            anchor="w",
            font=("Segoe UI", 16, "bold")
        )
        search_label.pack(anchor="w", pady=(0, 6))

        search_row = ttk.Frame(search_panel, style="Panel.TFrame")
        search_row.pack(fill=tk.X)

        search_entry_holder = tk.Frame(
            search_row,
            bg=self.entry_bg,
            bd=0,
            highlightthickness=0
        )
        search_entry_holder.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.search_entry = tk.Entry(
            search_entry_holder,
            textvariable=self.search_var,
            bg=self.entry_bg,
            fg=self.text,
            insertbackground=self.text,
            relief=tk.FLAT,
            borderwidth=0,
            font=("Segoe UI", 12)
        )
        self.search_entry.pack(fill=tk.X, expand=True, padx=(10, 8), pady=8)
        self.search_entry.bind("<Return>", lambda event: self.run_search())

        search_button = ttk.Button(
            search_row,
            text="Search",
            style="Accent.TButton",
            command=self.run_search
        )
        search_button.pack(side=tk.LEFT, padx=(10, 0))

        options_row = ttk.Frame(search_panel, style="Panel.TFrame")
        options_row.pack(fill=tk.X, pady=(10, 0))

        exact_checkbox = ttk.Checkbutton(
            options_row,
            text="Exact item name",
            variable=self.exact_match_var,
            style="App.TCheckbutton"
        )
        exact_checkbox.pack(side=tk.LEFT)

        example_label = ttk.Label(
            options_row,
            text="Examples: starfruit, cave carrot, battery pack, prismatic shard, hardwood",
            style="Muted.TLabel"
        )
        example_label.pack(side=tk.LEFT, padx=(18, 0))

        results_panel = ttk.Frame(outer, style="Panel.TFrame", padding=14)
        results_panel.pack(fill=tk.BOTH, expand=True)

        results_header = ttk.Frame(results_panel, style="Panel.TFrame")
        results_header.pack(fill=tk.X, pady=(0, 8))

        results_label = tk.Label(
            results_header,
            text="Results",
            bg=self.panel,
            fg=self.text,
            anchor="w",
            font=("Segoe UI", 16, "bold")
        )
        results_label.pack(side=tk.LEFT)

        clear_button = ttk.Button(
            results_header,
            text="Clear",
            style="App.TButton",
            command=self.clear_results
        )
        clear_button.pack(side=tk.RIGHT)

        self.summary_label = tk.Label(
            results_panel,
            text="Open a save file and search for an item.",
            bg=self.panel,
            fg=self.text,
            anchor="w",
            justify=tk.LEFT,
            font=("Segoe UI", 11)
        )
        self.summary_label.pack(fill=tk.X, pady=(0, 10))

        self.results_canvas = tk.Canvas(
            results_panel,
            bg="#141414",
            highlightthickness=0,
            bd=0
        )
        self.results_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.results_scrollbar = ttk.Scrollbar(
            results_panel,
            orient=tk.VERTICAL,
            command=self.results_canvas.yview
        )
        self.results_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.results_canvas.configure(yscrollcommand=self.results_scrollbar.set)

        self.cards_frame = tk.Frame(
            self.results_canvas,
            bg="#141414"
        )

        self.cards_window = self.results_canvas.create_window(
            (0, 0),
            window=self.cards_frame,
            anchor="nw"
        )

        self.cards_frame.bind(
            "<Configure>",
            lambda event: self.results_canvas.configure(
                scrollregion=self.results_canvas.bbox("all")
            )
        )

        self.results_canvas.bind("<Configure>", self.on_results_canvas_configure)

        self.results_canvas.bind_all("<MouseWheel>", self.on_mousewheel)

        status_bar = ttk.Label(
            outer,
            textvariable=self.status_var,
            style="Status.TLabel"
        )
        status_bar.pack(fill=tk.X, pady=(10, 0))

    def on_mousewheel(self, event):
        self.results_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")


    def on_results_canvas_configure(self, event):
        self.results_canvas.itemconfigure(self.cards_window, width=event.width)

        if self.card_reflow_job is not None:
            self.root_window.after_cancel(self.card_reflow_job)

        self.card_reflow_job = self.root_window.after(120, self.reflow_cards)


    def clear_card_widgets(self):
        for widget in self.cards_frame.winfo_children():
            widget.destroy()

        self.card_widgets = []
        self.current_cards = []

        self.results_canvas.yview_moveto(0)


    def get_card_column_count(self):
        width = self.results_canvas.winfo_width()

        if width >= 1050:
            return 3

        if width >= 700:
            return 2

        return 1


    def reflow_cards(self):
        if not self.current_cards:
            return

        for widget in self.cards_frame.winfo_children():
            widget.destroy()

        self.card_widgets = []

        column_count = self.get_card_column_count()

        for col in range(column_count):
            self.cards_frame.grid_columnconfigure(col, weight=1, uniform="cardcols")

        for index, card in enumerate(self.current_cards):
            row = index // column_count
            col = index % column_count

            card_widget = self.create_result_card(self.cards_frame, card)
            card_widget.grid(
                row=row,
                column=col,
                sticky="nsew",
                padx=8,
                pady=8
            )

            self.card_widgets.append(card_widget)

        self.cards_frame.update_idletasks()
        self.results_canvas.configure(scrollregion=self.results_canvas.bbox("all"))


    def render_result_cards(self, results, query, match_mode):
        self.clear_card_widgets()

        if not results:
            self.summary_label.configure(
                text=f"No matches found for {query}.\nTry a shorter search or turn off exact item name."
            )
            return

        total_stack = sum(item["stack"] for item in results)
        match_records = len(results)
        cards = build_location_cards(results)

        self.summary_label.configure(
            text=(
                f"Search: {query}\n"
                f"Mode: {match_mode}\n"
                f"Found {total_stack} total item(s) across {match_records} match record(s)."
            )
        )

        self.current_cards = cards
        self.reflow_cards()

    def get_sheet_info_for_item(self, item_id, item_kind, big_craftable=False):
        if big_craftable:
            return "craftables", CRAFTABLE_SPRITE_WIDTH, CRAFTABLE_SPRITE_HEIGHT, CRAFTABLE_SPRITES_PER_ROW

        if item_kind in ["Object", "Ring"]:
            return "springobjects", ITEM_SPRITE_SIZE, ITEM_SPRITE_SIZE, ITEM_SPRITES_PER_ROW

        if item_kind == "MeleeWeapon":
            return "weapons", WEAPON_SPRITE_SIZE, WEAPON_SPRITE_SIZE, WEAPON_SPRITES_PER_ROW

        if item_kind in ["Tool", "Hoe", "Pickaxe", "Axe", "WateringCan", "FishingRod", "Pan"]:
            return "tools", TOOL_SPRITE_SIZE, TOOL_SPRITE_SIZE, TOOL_SPRITES_PER_ROW

        return "", 0, 0, 0

    def get_item_icon(self, item_id, item_kind="", big_craftable=False):
        cleaned_id = clean_text(item_id)
        cleaned_kind = clean_text(item_kind)

        if not cleaned_id:
            return self.placeholder_icon

        sheet_name, sprite_width, sprite_height, sprites_per_row = self.get_sheet_info_for_item(
            cleaned_id,
            cleaned_kind,
            big_craftable
        )

        if not sheet_name:
            return self.placeholder_icon

        cache_key = f"{sheet_name}:{cleaned_kind}:{cleaned_id}:{big_craftable}"

        if cache_key in self.icon_cache:
            return self.icon_cache[cache_key]

        try:
            numeric_id = int(cleaned_id)
        except ValueError:
            if sheet_name == "tools":
                numeric_id = TOOL_ICON_INDEX_BY_ID.get(cleaned_id)

                if numeric_id is None:
                    return self.placeholder_icon
            else:
                return self.placeholder_icon

        sheet = self.sprite_sheets.get(sheet_name)

        if sheet is None:
            return self.placeholder_icon

        col = numeric_id % sprites_per_row
        row = numeric_id // sprites_per_row

        left = col * sprite_width
        top = row * sprite_height
        right = left + sprite_width
        bottom = top + sprite_height

        if right > sheet.width or bottom > sheet.height:
            return self.placeholder_icon

        icon = sheet.crop((left, top, right, bottom))

        scale = min(DISPLAY_ICON_SIZE / icon.width, DISPLAY_ICON_SIZE / icon.height)
        new_width = max(1, int(icon.width * scale))
        new_height = max(1, int(icon.height * scale))

        icon = icon.resize((new_width, new_height), Image.Resampling.NEAREST)

        photo_icon = ImageTk.PhotoImage(icon)
        self.icon_cache[cache_key] = photo_icon

        return photo_icon

    def create_result_card(self, parent, card):
        card_frame = tk.Frame(
            parent,
            bg=self.panel,
            bd=0,
            highlightthickness=1,
            highlightbackground="#3f3f3f"
        )

        card_frame.grid_columnconfigure(1, weight=1)

        icon_holder = tk.Frame(
            card_frame,
            bg="#101010",
            width=78,
            height=78,
            highlightthickness=1,
            highlightbackground="#555555"
        )
        icon_holder.grid(row=0, column=0, rowspan=4, padx=12, pady=12, sticky="nw")
        icon_holder.grid_propagate(False)

        item_icon = self.get_item_icon(
            card["item_id"],
            card.get("item_kind", ""),
            card.get("big_craftable", False)
        )

        if item_icon is not None:
            icon_label = tk.Label(
                icon_holder,
                image=item_icon,
                bg="#101010"
            )
        else:
            icon_label = tk.Label(
                icon_holder,
                text="?",
                bg="#101010",
                fg=self.text,
                font=("Segoe UI", 24, "bold")
            )

        icon_label.place(relx=0.5, rely=0.5, anchor="center")

        container, location, region = split_context_for_card(card["context"])

        title_text = f"{card['stack']} {card['name']}"

        title_label = tk.Label(
            card_frame,
            text=title_text,
            bg=self.panel,
            fg=self.text,
            anchor="w",
            justify=tk.LEFT,
            font=("Segoe UI", 13, "bold")
        )
        title_label.grid(row=0, column=1, sticky="ew", padx=(0, 12), pady=(12, 2))

        item_kind = card.get("item_kind", "")
        id_text = f"ID {card['item_id']}" if card["item_id"] else "ID unknown"

        if item_kind:
            id_text = f"{id_text} | {item_kind}"

        if card.get("big_craftable", False):
            id_text = f"{id_text} | BigCraftable"

        id_label = tk.Label(
            card_frame,
            text=id_text,
            bg=self.panel,
            fg=self.muted,
            anchor="w",
            justify=tk.LEFT,
            font=("Segoe UI", 9)
        )
        id_label.grid(row=1, column=1, sticky="ew", padx=(0, 12), pady=(0, 8))

        details = []

        if container:
            details.append(f"Container: {container}")

        if location:
            details.append(f"Location: {location}")

        if region:
            details.append(f"Area: {region}")

        if not details:
            details.append(card["context"])

        details_label = tk.Label(
            card_frame,
            text="\n".join(details),
            bg=self.panel,
            fg=self.text,
            anchor="w",
            justify=tk.LEFT,
            font=("Segoe UI", 10)
        )
        details_label.grid(row=2, column=1, sticky="ew", padx=(0, 12), pady=(0, 12))

        return card_frame

    def set_output(self, text):
        self.summary_label.configure(text=text)
        self.clear_card_widgets()
    
    def append_output(self, text):
        current = self.summary_label.cget("text")
        self.summary_label.configure(text=current + text)

    def write_intro(self):
        self.clear_card_widgets()

        self.summary_label.configure(
            text=(
                "1. Click Open Save File.\n"
                "2. Pick your Stardew save file.\n"
                "3. Search for an item name.\n\n"
                "This tool reads your save file only. It does not edit or write to the save."
            )
        )

    def open_save_file(self):
        initial_dir = guess_save_folder()

        file_path = filedialog.askopenfilename(
            title="Open Stardew save file",
            initialdir=initial_dir,
            filetypes=[
                ("Stardew save files", "*"),
                ("XML files", "*.xml"),
                ("All files", "*.*")
            ]
        )

        if not file_path:
            return

        try:
            tree = ET.parse(file_path)
            self.xml_root = tree.getroot()
            self.parent_map = build_parent_map(self.xml_root)
            self.save_path = file_path

            file_name = os.path.basename(file_path)
            folder_name = os.path.basename(os.path.dirname(file_path))

            self.path_var.set(f"Loaded: {folder_name}\\{file_name}")
            self.status_var.set("Save loaded. Search for an item.")
            self.search_entry.focus_set()

            self.set_output(
                "Save loaded successfully.\n\n"
                f"{file_path}\n\n"
                "Search for an item name above."
            )

        except Exception as error:
            messagebox.showerror("Could not open save", str(error))
            self.status_var.set("Could not open save file.")

    def run_search(self):
        if self.xml_root is None or self.parent_map is None:
            messagebox.showwarning("No save loaded", "Open a Stardew save file first.")
            self.status_var.set("No save loaded.")
            return

        query = clean_text(self.search_var.get())

        if not query:
            messagebox.showwarning("No item search", "Type an item name first.")
            self.status_var.set("Type an item name first.")
            return

        try:
            results = search_save(
                self.xml_root,
                self.parent_map,
                query,
                exact_match=self.exact_match_var.get()
            )

            match_mode = "exact item name" if self.exact_match_var.get() else "contains"
            self.render_result_cards(results, query, match_mode)

            if results:
                total_stack = sum(item["stack"] for item in results)
                self.status_var.set(f"Found {total_stack} total item(s) for {query}.")
            else:
                self.status_var.set(f"No matches found for {query}.")

        except Exception as error:
            messagebox.showerror("Search failed", str(error))
            self.status_var.set("Search failed.")


    def clear_results(self):
        self.search_var.set("")
        self.write_intro()
        self.status_var.set("Cleared.")
        self.search_entry.focus_set()

def main():
    root_window = tk.Tk()
    app = StardewItemFinderApp(root_window)
    root_window.mainloop()


if __name__ == "__main__":
    main()