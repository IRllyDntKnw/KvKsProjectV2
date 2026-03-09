import os
import re
import json
import winreg

def get_steam_path_from_registry():
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam")
        steam_path, _ = winreg.QueryValueEx(key, "SteamPath")
        return steam_path
    except FileNotFoundError:
        return None

def find_steam_libraries():
    """
    Returns a list of Steam library paths by parsing libraryfolders.vdf
    """

    default_steam_path = get_steam_path_from_registry()
    vdf_path = os.path.join(default_steam_path, "steamapps", "libraryfolders.vdf")

    if not os.path.exists(vdf_path):
        return []
    
    libraries = []
    with open(vdf_path, "r", encoding="utf-8") as f:
        content = f.read()
        matches = re.findall(r'"path"\s*"([^"]+)"', content)
        libraries.extend(matches)

    return libraries

def find_kovaaks():
    """
    returns the full path to FPSAimTrainer installation folder, or None if not found
    """
    libraries = find_steam_libraries()

    for lib in libraries:
        candidate = os.path.join(lib, "steamapps", "common", "FPSAimTrainer")
        if os.path.exists(candidate):
            return candidate
    
    return None