import os
import re
import csv
import sqlite3
import json
import winreg

conn = sqlite3.connect("kovaaks_stats.db")
cursor = conn.cursor()

def initialize_db():
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS runs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        filename TEXT UNIQUE,
        scenario TEXT,
        run_date TEXT,
        score INTEGER
    )
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS parsed_files (
        filename TEXT PRIMARY KEY,
        parsed_at TEXT
    )
    """)

    conn.commit()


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

def insert_run(cursor, data: dict):
    cursor.execute("""
    INSERT INTO runs (filename, scenario, run_date, score)
    VALUES (?, ?, ?, ?)
    """, (data["filename"], data["scenario"], data["run_date"], data["score"]))  
    

def parse_stats():
    # for entry in os.scandir(os.path.join(find_kovaaks(), "FPSAimTrainer", "stats")):
    initialize_db()
    scenarios = set()
    statsdir = os.path.join(find_kovaaks(), "FPSAimTrainer", "stats")
    # testpath = "E:\SteamLibrary\steamapps\common\FPSAimTrainer\FPSAimTrainer\stats\Whisphere - Challenge - 2025.09.29-12.20.46 Stats.csv"
    for entry in os.scandir(statsdir):
        if not entry.name.endswith(".csv"):
            continue

        filename = entry.name
        scenario, date = parse_filename(filename)  
        date = date.replace(" Stats.csv", "")
        scenarios.add(scenario)

        cursor.execute(
            "SELECT 1 FROM parsed_files WHERE filename=?",
            (filename,)
        )

        if cursor.fetchone():
            continue

        data = {
            "filename":filename,
            "scenario": scenario,
            "run_date": date        
        } 

        data.update({"score": parse_csv_for_score(entry)})

        insert_run(cursor, data)

        cursor.execute(
            "INSERT INTO parsed_files VALUES (?, CURRENT_TIMESTAMP)",
            (filename,)
        )

        conn.commit()

    return 

def parse_filename(filename):
    name = filename.replace("Stats.csv", "")

    parts = name.split(" - ")

    date = parts[-1]

    scenario = " - ".join(parts[:-1])

    return scenario, date

def parse_csv_for_score(path) -> float: 
    # find scores field in csv
    with open (path, 'r') as f:
        csv_reader = csv.reader(f)
        for row in csv_reader:
            if (row and row[0] == "Score:"):
                return float(row[1])
    return None


parse_stats()
"""kovaaks_path = find_kovaaks()
if kovaaks_path:
    stats_path = os.path.join(kovaaks_path, "FPSAimTrainer", "stats")
    print("Kovaaks stats folder found at: ", stats_path)
else:
    print("could not find Kovaak's installation folder automatically.")"""