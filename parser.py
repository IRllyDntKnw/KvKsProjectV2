import os
import re
import csv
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

def parse_stats():
    # for entry in os.scandir(os.path.join(find_kovaaks(), "FPSAimTrainer", "stats")):
    entry = os.path.join(find_kovaaks(), "FPSAimTrainer", "stats", "Whisphere - Challenge - 2026.03.08-21.53.03 Stats")
    with open(entry, 'r') as f:
        csv_reader = csv.reader(f)
        for row in csv_reader:
            print(row)
    return 0

parse_stats()
"""kovaaks_path = find_kovaaks()
if kovaaks_path:
    stats_path = os.path.join(kovaaks_path, "FPSAimTrainer", "stats")
    print("Kovaaks stats folder found at: ", stats_path)
else:
    print("could not find Kovaak's installation folder automatically.")"""