#!/usr/bin/env python3
"""
Card Shop Sim — Full Historical Board Games (Top 1,500) & Tabletop RPGs (~600) Builder
Generates:
  - data/boardgames.json
  - data/rpgs.json

Zero-auth, stdlib-only Python 3 script for GitHub Actions:
  1. Board Games: pulls latest daily ranking CSV from beefsack/bgg-ranking-historicals
     (31,800+ ranked BGG games), enriches via Wikidata SPARQL (P2339), and merges
     curated pre-1999 vintage collector classics & evergreens.
  2. Tabletop RPGs: queries Wikidata SPARQL (Q1643932, sorted by Wikipedia notability)
     and merges a curated 1974–2026 flagship backbone with authentic edition-to-OOP dates
     and scarcity tiers.
  3. Cover Art (v5.2.1): When BGG_API_TOKEN is set, fetches real cover art via the
     unified BoardGameGeek XML API2 (https://boardgamegeek.com/xmlapi2, which serves
     both boardgame and rpgitem/rpgissue entries under the same Bearer token), using
     incremental caching, 20-ID batching, top-3 candidate resolution, and 5.2s pacing.
"""

import argparse
import csv
import datetime
import hashlib
import io
import json
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent if Path(__file__).resolve().parent.name == "scripts" else Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

USER_AGENT = "CardShopSimCatalog/5.2"
TARGET_BG_COUNT = 1500
TARGET_RPG_COUNT = 600

# Unified bare domain ONLY (never www). BoardGameGeek XML API2 serves boardgame,
# rpgitem, and rpgissue entries on boardgamegeek.com under the same Bearer token.
BGG_API_BASE = "https://boardgamegeek.com/xmlapi2"
RPGG_API_BASE = "https://boardgamegeek.com/xmlapi2"
GEEKDO_IMG_PREFIX = "https://cf.geekdo-images.com/"
BGG_BATCH_SIZE = 20
BGG_RATE_DELAY_SEC = 5.2
MAX_BG_FALLBACK_SEARCHES = int(os.environ.get("BGG_MAX_SEARCHES", "40") or "40")
MAX_RPG_FALLBACK_SEARCHES = int(os.environ.get("RPGG_MAX_SEARCHES", "160") or "160")

# =====================================================================
# CURATED EVERGREEN BOARD GAMES (Stay In-Print across eras)
# =====================================================================
EVERGREEN_BG_NAMES = {
    "catan", "the settlers of catan", "carcassonne", "ticket to ride",
    "ticket to ride: europe", "pandemic", "dominion", "7 wonders",
    "7 wonders duel", "splendor", "codenames", "azul", "wingspan",
    "terraforming mars", "scythe", "root", "everdell", "cascadia",
    "ark nova", "dune: imperium", "heat: pedal to the metal", "sky team",
    "gloomhaven", "brass: birmingham", "spirit island", "twilight imperium",
    "twilight struggle", "agricola", "puerto rico", "power grid",
    "lords of waterdeep", "terra mystica", "castles of burgundy",
    "the castles of burgundy", "acquire", "cosmic encounter", "diplomacy",
    "chess", "go", "crokinole", "hive", "patchwork", "jaipur",
    "king of tokyo", "dixit", "betrayal at house on the hill",
    "dead of winter", "clank!", "quacks of quedlinburg",
    "the quacks of quedlinburg", "viticulture", "concordia", "great western trail",
    "a feast for odin", "mage knight", "arkham horror: the card game",
    "marvel champions", "nemesis", "eclipse", "blood rage", "kemet",
    "dune: imperium - uprising", "arcs", "wyrmspan", "forest shuffle",
    "sea salt & paper", "scout", "wavelength", "just one", "decrypto",
    "secret hitler", "the resistance", "avalon", "coup", "love letter",
    "sushi go!", "skull", "camel up", "for sale", "no thanks!", "hanabi",
    "the crew", "sagrada", "calico", "parks", "flamecraft", "harmonies"
}

# =====================================================================
# CURATED FLAGSHIP & PRE-1999 VINTAGE BOARD GAMES
# (id, name, short, date, oopDate, msrp, rank, genre, sub, accent, scarcity, award, size)
# scarcity: 0=Evergreen/Normal, 1=Standard OOP, 2=Scarce Vintage, 3=Grail Collector OOP
# =====================================================================
CURATED_BG = [
    # Pre-1999 Vintage Collector Legends & Classics
    ("diplomacy", "Diplomacy (1959 Classic)", "Diplomacy", "1959-01-01", None, 39.99, 420, "War & History", "Pure Negotiation Classic", "#475569", 0, 0, 3),
    ("acquire", "Acquire (Avalon Hill)", "Acquire", "1964-01-01", None, 38.00, 260, "Euro Strategy", "Stock Merger Classic", "#2563eb", 0, 0, 3),
    ("cosmic", "Cosmic Encounter (Eon '77)", "Cosmic Enc.", "1977-08-01", "1991-01-01", 54.00, 175, "Sci-Fi & Space", "Asymmetric Sci-Fi Pioneer", "#7c3aed", 2, 0, 3),
    ("dune79", "Dune (1979 Avalon Hill)", "Dune '79", "1979-08-01", "1986-01-01", 49.00, 140, "Sci-Fi & Space", "Grail 1979 Strategy Classic", "#b45309", 3, 0, 3),
    ("magic_realm", "Magic Realm (1979)", "Magic Realm", "1979-10-01", "1987-01-01", 49.00, 520, "Dungeon & Ameri", "Cult Sandbox Fantasy Grail", "#7f1d1d", 3, 0, 4),
    ("civ80", "Civilization (1980 Hartland)", "Civ '80", "1980-08-01", "1996-01-01", 55.00, 410, "War & History", "Epic Ancient Trading Game", "#a16207", 3, 0, 4),
    ("titan80", "Titan (1980 Avalon Hill)", "Titan", "1980-10-01", "1995-01-01", 48.00, 560, "Dungeon & Ameri", "Monster-Stacking Classic", "#991b1b", 2, 0, 4),
    ("dark_tower", "Dark Tower (1981 Electronic)", "Dark Tower", "1981-09-01", "1984-01-01", 59.00, 620, "Dungeon & Ameri", "Legendary Electronic Grail!", "#6d28d9", 3, 0, 4),
    ("axis_allies", "Axis & Allies (1981 MB)", "Axis & Allies", "1981-06-01", "1998-01-01", 49.99, 640, "War & History", "WWII Tabletop Titan", "#334155", 2, 0, 4),
    ("sherlock81", "Sherlock Holmes: Consulting Det.", "Sherlock '81", "1981-10-01", None, 44.99, 130, "Co-Op & Survival", "Victorian Mystery Classic", "#1e293b", 0, 1, 3),
    ("crossbows", "Crossbows & Catapults (1983)", "Crossbows", "1983-10-01", "1988-01-01", 39.99, 980, "Vintage Classic", "80s Toy-Battle Grail", "#dc2626", 3, 0, 4),
    ("talisman2e", "Talisman 2nd Edition (1985)", "Talisman 2e", "1985-06-01", "1994-01-01", 44.00, 740, "Dungeon & Ameri", "Classic GW Fantasy Quest", "#7c2d12", 2, 0, 3),
    ("asl85", "Advanced Squad Leader (1985)", "ASL '85", "1985-08-01", "1998-01-01", 79.00, 390, "War & History", "Ultimate WWII Wargame", "#475569", 2, 0, 4),
    ("1830", "1830: Railways & Robber Barons", "1830", "1986-08-01", "1997-01-01", 59.00, 290, "Euro Strategy", "Iconic 18xx Rail Classic", "#0f766e", 2, 0, 3),
    ("fireball86", "Fireball Island (1986 MB)", "Fireball Isl.", "1986-09-01", "1989-01-01", 39.99, 890, "Vintage Classic", "3D Vul-Kar Marble Grail!", "#ea580c", 3, 0, 4),
    ("blood_bowl", "Blood Bowl (1986 GW)", "Blood Bowl", "1986-10-01", "1994-01-01", 59.99, 250, "Dungeon & Ameri", "Fantasy Football Classic", "#b91c1c", 2, 0, 4),
    ("merchant88", "Merchant of Venus (1988)", "Merch. Venus", "1988-08-01", "1996-01-01", 54.00, 480, "Sci-Fi & Space", "Vintage Space-Trading Gem", "#0284c7", 3, 0, 3),
    ("fmp88", "Full Métal Planète (1988)", "Full Métal", "1988-10-01", "1993-01-01", 65.00, 690, "Sci-Fi & Space", "Ultra-Rare French Sci-Fi", "#4338ca", 3, 0, 4),
    ("heroquest", "HeroQuest (1989 MB/GW)", "HeroQuest", "1989-09-01", "1994-01-01", 49.99, 320, "Dungeon & Ameri", "Beloved 80s Dungeon Grail!", "#991b1b", 3, 0, 4),
    ("space_hulk", "Space Hulk 1st Edition (1989)", "Space Hulk", "1989-10-01", "1993-01-01", 59.99, 240, "Sci-Fi & Space", "40k Corridor Horror Grail!", "#1e293b", 3, 0, 4),
    ("modern_art", "Modern Art (1992 Knizia)", "Modern Art", "1992-10-01", None, 34.99, 195, "Euro Strategy", "Pure Auction Masterpiece", "#d97706", 0, 0, 3),
    ("roborally", "RoboRally (1994)", "RoboRally", "1994-08-01", "2001-01-01", 42.00, 440, "Sci-Fi & Space", "Richard Garfield Chaos", "#dc2626", 2, 0, 3),
    ("catan", "The Settlers of Catan", "Catan", "1995-09-01", None, 44.00, 150, "Euro Strategy", "Spiel Winner · Modern Boom", "#d97706", 0, 1, 3),
    ("el_grande", "El Grande", "El Grande", "1995-10-01", None, 49.00, 88, "Euro Strategy", "Spiel Winner · Area Control", "#b45309", 0, 1, 3),
    ("tigris", "Tigris & Euphrates (1997)", "Tigris & Euph.", "1997-10-01", "2018-01-01", 54.00, 95, "Euro Strategy", "Knizia Tile-Laying Masterpiece", "#0f766e", 2, 0, 3),
    ("bgg_ra", "Ra (1999 Knizia)", "Ra", "1999-10-01", None, 49.99, 110, "Euro Strategy", "Push-Your-Luck Auction", "#ca8a04", 0, 0, 3),
    # 2000–2025 Modern Pillars
    ("carcassonne", "Carcassonne", "Carcassonne", "2000-10-01", None, 36.00, 170, "Abstract & Family", "Spiel Winner · Tile Classic", "#0284c7", 0, 1, 3),
    ("puerto_rico", "Puerto Rico", "Puerto Rico", "2002-05-01", None, 46.00, 48, "Euro Strategy", "Role Selection Euro Legend", "#0f766e", 0, 0, 3),
    ("ticket_ride", "Ticket to Ride", "Ticket to Ride", "2004-04-01", None, 49.99, 145, "Abstract & Family", "Spiel Winner · Train Classic", "#1d4ed8", 0, 1, 3),
    ("betrayal", "Betrayal at House on the Hill", "Betrayal", "2004-10-01", None, 49.99, 410, "Dungeon & Ameri", "Haunted Mansion Horror", "#15803d", 0, 0, 3),
    ("twilight_str", "Twilight Struggle", "Twilight Str.", "2005-12-01", None, 59.00, 14, "War & History", "2-Player Cold War Epic", "#b91c1c", 0, 0, 3),
    ("agricola", "Agricola", "Agricola", "2007-10-01", None, 59.99, 36, "Euro Strategy", "Worker Placement Classic", "#65a30d", 0, 1, 3),
    ("pandemic", "Pandemic", "Pandemic", "2008-03-01", None, 44.99, 115, "Co-Op & Survival", "Co-Op Crisis Landmark", "#0ea5e9", 0, 0, 3),
    ("dominion", "Dominion", "Dominion", "2008-10-01", None, 44.99, 105, "Deckbuilder", "Spiel Winner · 1st Deckbuilder", "#a16207", 0, 1, 3),
    ("seven_wonders", "7 Wonders", "7 Wonders", "2010-10-01", None, 54.99, 75, "Euro Strategy", "Kennerspiel · Card Drafting", "#ca8a04", 0, 1, 3),
    ("waterdeep", "Lords of Waterdeep", "Waterdeep", "2012-03-20", None, 54.99, 82, "Euro Strategy", "D&D Worker Placement", "#9333ea", 0, 0, 3),
    ("terra_mystica", "Terra Mystica", "Terra Mystica", "2012-10-18", None, 74.99, 25, "Euro Strategy", "Heavy Asymmetric Euro", "#c2410c", 0, 0, 4),
    ("splendor", "Splendor", "Splendor", "2014-03-01", None, 39.99, 185, "Abstract & Family", "Gem Engine Builder", "#0284c7", 0, 0, 3),
    ("codenames", "Codenames", "Codenames", "2015-08-01", None, 24.99, 125, "Party & Social", "Spiel Winner · Party Smash", "#dc2626", 0, 1, 3),
    ("scythe", "Scythe", "Scythe", "2016-08-01", None, 89.99, 19, "Euro Strategy", "1920s Mech Strategy", "#475569", 0, 0, 4),
    ("terraforming", "Terraforming Mars", "Terra. Mars", "2016-09-01", None, 69.99, 7, "Sci-Fi & Space", "Sci-Fi Card Engine Titan", "#ea580c", 0, 0, 3),
    ("gloomhaven", "Gloomhaven", "Gloomhaven", "2017-03-01", None, 139.99, 3, "Dungeon & Ameri", "Legacy Dungeon Campaign", "#78350f", 0, 0, 4),
    ("azul", "Azul", "Azul", "2017-10-01", None, 39.99, 68, "Abstract & Family", "Spiel Winner · Tile Drafting", "#2563eb", 0, 1, 3),
    ("root", "Root", "Root", "2018-08-01", None, 59.99, 28, "War & History", "Woodland Asymmetric War", "#15803d", 0, 0, 3),
    ("wingspan", "Wingspan", "Wingspan", "2019-03-08", None, 64.99, 27, "Euro Strategy", "Kennerspiel · Bird Phenomenon", "#0d9488", 0, 1, 3),
    ("dune_imp", "Dune: Imperium", "Dune: Imp.", "2020-12-01", None, 59.99, 6, "Deckbuilder", "Deckbuilding + Workers", "#d97706", 0, 0, 3),
    ("cascadia", "Cascadia", "Cascadia", "2021-09-01", None, 39.99, 44, "Abstract & Family", "Spiel Winner · Nature Puzzle", "#16a34a", 0, 1, 3),
    ("ark_nova", "Ark Nova", "Ark Nova", "2021-10-14", None, 74.99, 4, "Euro Strategy", "Modern Zoo Heavyweight", "#0f766e", 0, 0, 4),
    ("heat_pedal", "Heat: Pedal to the Metal", "Heat", "2022-11-04", None, 74.99, 38, "Abstract & Family", "1960s Hand-Mgmt Racing", "#e11d48", 0, 0, 3),
    ("sky_team", "Sky Team", "Sky Team", "2023-10-01", None, 29.99, 55, "Co-Op & Survival", "Spiel Winner · 2p Cockpit", "#2563eb", 0, 1, 3),
    ("arcs", "Arcs: Conflict in the Reach", "Arcs", "2024-10-01", None, 59.99, 52, "Sci-Fi & Space", "Leder Games Space Opera", "#7c3aed", 0, 0, 3),
]

# =====================================================================
# CURATED FLAGSHIP & PRE-1999 VINTAGE TABLETOP RPGs (1974–2026)
# (id, name, short, date, oopDate, msrp, rank, genre, sub, accent, scarcity, award, size)
# =====================================================================
CURATED_RPG = [
    # 1974–1989 Golden Vintage Era (Pre-1999 OOP Collector Grails!)
    ("odd74", "Dungeons & Dragons (1974 White Box)", "OD&D '74", "1974-01-26", "1979-01-01", 29.95, 1, "Classic Fantasy", "TSR Original 3-Booklet Grail!", "#78350f", 3, 1, 3),
    ("tft75", "Tunnels & Trolls (1975)", "Tunnels/Trolls", "1975-06-01", "1986-01-01", 19.95, 45, "Classic Fantasy", "Early Solo-Friendly Classic", "#92400e", 2, 0, 2),
    ("empire_petal", "Empire of the Petal Throne (1975)", "Petal Throne", "1975-07-01", "1983-01-01", 34.95, 65, "Classic Fantasy", "TSR Tékumel Boxed Grail", "#b45309", 3, 0, 3),
    ("traveller77", "Traveller (1977 Little Black Books)", "Traveller '77", "1977-07-22", "1987-01-01", 24.95, 5, "Sci-Fi & Cyberpunk", "GDW Classic Sci-Fi Boxed Set", "#1e293b", 3, 1, 3),
    ("adnd1e_mm", "AD&D 1st Ed. Monster Manual (1977)", "AD&D 1e MM", "1977-12-01", "1989-04-01", 24.95, 4, "Classic Fantasy", "First TSR Hardcover Rulebook", "#991b1b", 3, 1, 2),
    ("adnd1e_phb", "AD&D 1st Ed. Player's Handbook", "AD&D 1e PHB", "1978-06-01", "1989-04-01", 24.95, 2, "Classic Fantasy", "Iconic Demon Idol Cover Grail!", "#b91c1c", 3, 1, 2),
    ("runequest78", "RuneQuest 1st Edition (1978)", "RuneQuest 1e", "1978-08-01", "1984-01-01", 24.95, 18, "Classic Fantasy", "Chaosium Glorantha d100", "#15803d", 2, 0, 2),
    ("gamma78", "Gamma World 1st Edition (1978)", "Gamma World", "1978-08-15", "1983-01-01", 24.95, 32, "Sci-Fi & Cyberpunk", "TSR Post-Apocalyptic Box", "#65a30d", 3, 0, 3),
    ("adnd1e_dmg", "AD&D 1st Ed. Dungeon Master's Guide", "AD&D 1e DMG", "1979-08-01", "1989-04-01", 24.95, 3, "Classic Fantasy", "Gygax Efreeti Cover Legend", "#9a3412", 3, 1, 2),
    ("top_secret80", "Top Secret (1980 TSR Espionage)", "Top Secret", "1980-08-01", "1987-01-01", 22.95, 72, "Universal & Pulp", "TSR Cold War Spy Boxed Set", "#334155", 2, 0, 3),
    ("dnd_bx81", "D&D Basic Set (1981 Moldvay B/X)", "D&D B/X '81", "1981-01-01", "1983-05-01", 24.95, 6, "OSR & Indie", "Erol Otus Cover OSR Gold!", "#dc2626", 3, 1, 3),
    ("coc1e", "Call of Cthulhu 1st Ed. (1981 Box)", "Cthulhu 1e", "1981-10-01", "1986-01-01", 27.95, 7, "Horror & Cosmic", "Chaosium Cosmic Horror Grail!", "#14532d", 3, 1, 3),
    ("champions81", "Champions 1st Ed. (1981 Hero)", "Champions", "1981-08-01", "1989-01-01", 24.95, 42, "Universal & Pulp", "Point-Buy Superhero Pioneer", "#2563eb", 2, 0, 2),
    ("star_front82", "Star Frontiers (1982 TSR)", "Star Front.", "1982-08-01", "1986-01-01", 24.95, 55, "Sci-Fi & Cyberpunk", "Classic TSR Space Opera Box", "#0284c7", 2, 0, 3),
    ("dnd_redbox", "D&D Basic Red Box (1983 Mentzer)", "D&D Red Box", "1983-05-01", "1991-01-01", 24.95, 8, "Classic Fantasy", "Larry Elmore Dragon Box Grail!", "#b91c1c", 3, 1, 3),
    ("palladium83", "Palladium Fantasy RPG (1983)", "Palladium", "1983-07-01", "1996-01-01", 24.95, 68, "Classic Fantasy", "Early Siembieda Cult Classic", "#7c2d12", 2, 0, 2),
    ("merp84", "Middle-earth Role Playing (MERP)", "MERP '84", "1984-06-01", "1999-01-01", 29.95, 29, "Classic Fantasy", "ICE Tolkien Licensed Grail!", "#0f766e", 3, 0, 2),
    ("paranoia84", "Paranoia 1st Edition (1984 WEG)", "Paranoia 1e", "1984-08-01", "1989-01-01", 24.95, 24, "Sci-Fi & Cyberpunk", "Friend Computer Satire Box", "#dc2626", 2, 1, 3),
    ("marvel84", "Marvel Super Heroes (1984 FASERIP)", "Marvel '84", "1984-08-15", "1991-01-01", 26.95, 21, "Universal & Pulp", "Beloved TSR FASERIP Box!", "#1d4ed8", 3, 0, 3),
    ("pendragon85", "King Arthur Pendragon 1e (1985)", "Pendragon 1e", "1985-08-01", "1993-01-01", 29.95, 30, "Classic Fantasy", "Greg Stafford Arthurian Epic", "#a16207", 2, 1, 3),
    ("gurps1e", "GURPS Basic Set 1st Ed. (1986)", "GURPS 1e", "1986-04-01", "1988-08-01", 24.95, 44, "Universal & Pulp", "Steve Jackson Generic Box", "#475569", 2, 0, 3),
    ("wfrp1e", "Warhammer Fantasy Roleplay 1e", "WFRP 1e", "1986-10-01", "2005-03-01", 34.95, 11, "Classic Fantasy", "Grimdark Old World Grail!", "#7f1d1d", 3, 1, 2),
    ("sw_d6", "Star Wars: The RPG (1987 WEG d6)", "Star Wars d6", "1987-10-01", "1998-01-01", 29.95, 12, "Sci-Fi & Cyberpunk", "West End Games d6 Legend!", "#1d4ed8", 3, 1, 2),
    ("ars_magica", "Ars Magica 1st Edition (1987)", "Ars Magica", "1987-11-01", "1992-01-01", 24.95, 36, "Classic Fantasy", "Mythic Europe Troupe Magic", "#6d28d9", 2, 0, 2),
    ("cp2013", "Cyberpunk 2013 Boxed Set (1988)", "Cyberpunk '13", "1988-08-01", "1990-08-01", 29.95, 39, "Sci-Fi & Cyberpunk", "R. Talsorian Original Box", "#0ea5e9", 3, 0, 3),
    ("adnd2e", "AD&D 2nd Edition Core Book (1989)", "AD&D 2e", "1989-04-01", "2000-08-10", 29.99, 9, "Classic Fantasy", "TSR 90s Flagship Fantasy", "#991b1b", 2, 1, 2),
    ("sr1e", "Shadowrun 1st Edition (1989)", "Shadowrun 1e", "1989-08-01", "1992-08-01", 29.95, 19, "Sci-Fi & Cyberpunk", "FASA Cyberpunk + Magic", "#0f766e", 2, 1, 2),
    # 1990–1999 90s Indie & Gothic Boom
    ("cp2020", "Cyberpunk 2020 Core Book (1990)", "Cyberpunk 2020", "1990-08-01", "2020-11-14", 32.00, 14, "Sci-Fi & Cyberpunk", "Night City Iconic Chrome!", "#0284c7", 2, 1, 2),
    ("rifts90", "Rifts Core Rulebook (1990)", "Rifts", "1990-08-15", None, 29.95, 33, "Sci-Fi & Cyberpunk", "Gonzo Megaverse Classic", "#ea580c", 0, 0, 2),
    ("vtm1e", "Vampire: The Masquerade 1e (1991)", "Vampire 1e", "1991-08-01", "1992-08-01", 29.95, 13, "Gothic & Urban", "White Wolf Gothic Revolution", "#881337", 3, 1, 2),
    ("werewolf92", "Werewolf: The Apocalypse (1992)", "Werewolf '92", "1992-08-01", "2000-10-01", 29.95, 28, "Gothic & Urban", "World of Darkness Garou", "#991b1b", 2, 0, 2),
    ("sr2e", "Shadowrun 2nd Edition (1992)", "Shadowrun 2e", "1992-08-15", "1998-08-01", 32.00, 26, "Sci-Fi & Cyberpunk", "Golden-Era 90s Decking", "#0d9488", 2, 0, 2),
    ("mage93", "Mage: The Ascension (1993)", "Mage '93", "1993-08-01", "2000-01-01", 29.95, 25, "Gothic & Urban", "Reality-Bending WoD Classic", "#7c3aed", 2, 0, 2),
    ("earthdawn93", "Earthdawn 1st Edition (1993)", "Earthdawn", "1993-08-15", "1999-01-01", 32.00, 46, "Classic Fantasy", "FASA High-Magic Fourth World", "#15803d", 2, 0, 2),
    ("planescape", "Planescape Campaign Setting (1994)", "Planescape", "1994-04-01", "1999-01-01", 39.95, 15, "Classic Fantasy", "Tony DiTerlizzi Boxed Grail!", "#6d28d9", 3, 1, 3),
    ("falkenstein", "Castle Falkenstein (1994)", "Falkenstein", "1994-08-01", "2001-01-01", 34.95, 58, "Universal & Pulp", "Steampunk Card-Based RPG", "#b45309", 2, 1, 2),
    ("deadlands96", "Deadlands: The Weird West (1996)", "Deadlands", "1996-08-01", "2006-08-01", 34.95, 23, "Universal & Pulp", "Poker-Chips Weird West Hit", "#9a3412", 2, 1, 2),
    ("l5r97", "Legend of the Five Rings 1e (1997)", "L5R 1e", "1997-08-01", "2000-08-01", 32.95, 31, "Classic Fantasy", "Rokugan Samurai Roll-&-Keep", "#b91c1c", 2, 1, 2),
    ("gurps3e", "GURPS Basic Set 3e Revised", "GURPS 3e", "1998-01-01", "2004-08-19", 29.99, 34, "Universal & Pulp", "Universal Tabletop System", "#475569", 1, 0, 2),
    ("coc5e", "Call of Cthulhu 5th Ed. (5.5)", "Cthulhu 5e", "1998-06-01", "2004-07-01", 31.99, 20, "Horror & Cosmic", "Cosmic Horror · Chaosium", "#14532d", 1, 0, 2),
    ("sr3e", "Shadowrun 3rd Edition", "Shadowrun 3e", "1998-08-01", "2005-08-18", 34.99, 22, "Sci-Fi & Cyberpunk", "Cyberpunk Fantasy Fan-Fav", "#0f766e", 1, 0, 2),
    ("vtm_rev", "Vampire: The Masquerade Revised", "Vampire Rev.", "1998-09-01", "2004-08-21", 32.99, 16, "Gothic & Urban", "Peak 90s World of Darkness", "#881337", 1, 1, 2),
    ("7th_sea99", "7th Sea Player's Guide (1999)", "7th Sea 1e", "1999-08-01", "2016-08-01", 32.95, 43, "Universal & Pulp", "Swashbuckling Théah Classic", "#0284c7", 2, 1, 2),
    # 2000–2013 d20 Boom, Forge Indie & Pathfinder
    ("dnd3e_phb", "D&D 3rd Ed. Player's Handbook", "D&D 3e PHB", "2000-08-10", "2003-07-18", 29.95, 10, "Classic Fantasy", "d20 Revolution Launch!", "#b91c1c", 1, 1, 2),
    ("dnd3e_dmg", "D&D 3rd Ed. Dungeon Master's Guide", "D&D 3e DMG", "2000-09-01", "2003-07-18", 29.95, 27, "Classic Fantasy", "3e Core Hardcover", "#9a3412", 1, 0, 2),
    ("sw_d20", "Star Wars Roleplaying (d20)", "Star Wars d20", "2000-11-01", "2007-06-01", 39.95, 38, "Sci-Fi & Cyberpunk", "WotC Sci-Fi Hardcover", "#1d4ed8", 2, 0, 2),
    ("exalted01", "Exalted 1st Edition (2001)", "Exalted 1e", "2001-07-01", "2006-03-01", 34.95, 47, "Classic Fantasy", "Anime-Epic Solar Fantasy", "#d97706", 1, 0, 2),
    ("burning_wheel", "The Burning Wheel (2002)", "Burning Wheel", "2002-08-01", "2011-08-01", 34.95, 41, "OSR & Indie", "Character-Driven Cult Classic", "#78350f", 1, 0, 2),
    ("mm_hero", "Mutants & Masterminds 1e (2002)", "M&M 1e", "2002-11-01", "2005-10-01", 32.95, 49, "Universal & Pulp", "d20 Superhero Phenomenon", "#2563eb", 1, 1, 2),
    ("savage_worlds", "Savage Worlds Explorer's Ed.", "Savage Worlds", "2003-04-01", "2018-11-01", 24.99, 35, "Universal & Pulp", "Fast! Furious! Fun! Pulp", "#dc2626", 1, 1, 2),
    ("dnd35_phb", "D&D 3.5e Core Player's Handbook", "D&D 3.5e", "2003-07-18", "2008-06-06", 34.95, 10, "Classic Fantasy", "Beloved 3.5 Revision", "#dc2626", 2, 1, 2),
    ("eberron", "Eberron Campaign Setting (3.5e)", "Eberron", "2004-06-15", "2008-06-06", 39.95, 37, "Classic Fantasy", "Pulp Magitech Setting", "#ca8a04", 2, 1, 2),
    ("coc6e", "Call of Cthulhu 6th Edition", "Cthulhu 6e", "2004-07-01", "2014-10-01", 34.95, 29, "Horror & Cosmic", "Lovecraftian Evergreen", "#15803d", 1, 0, 2),
    ("gurps4e", "GURPS Basic Set 4e: Characters", "GURPS 4e", "2004-08-19", None, 49.95, 40, "Universal & Pulp", "Definitive Universal Edition", "#475569", 0, 0, 2),
    ("wfrp2e", "Warhammer Fantasy Roleplay 2e", "WFRP 2e", "2005-03-01", "2009-11-01", 39.95, 24, "Classic Fantasy", "Green Ronin Grimdark Hit", "#991b1b", 2, 1, 2),
    ("sr4e", "Shadowrun 4th Edition", "Shadowrun 4e", "2005-08-18", "2013-07-01", 39.99, 44, "Sci-Fi & Cyberpunk", "Wireless Matrix Era", "#0d9488", 1, 0, 2),
    ("dark_heresy", "Warhammer 40k: Dark Heresy", "Dark Heresy", "2008-01-25", "2014-08-01", 49.95, 31, "Sci-Fi & Cyberpunk", "40k Inquisition Investigation", "#1e293b", 2, 0, 2),
    ("dnd4e", "D&D 4th Edition Player's Handbook", "D&D 4e", "2008-06-06", "2014-08-19", 34.95, 21, "Tactical & Action", "Tactical Grid Combat Era", "#991b1b", 1, 0, 2),
    ("mouse_guard", "Mouse Guard Roleplaying Game", "Mouse Guard", "2008-11-01", None, 34.99, 46, "OSR & Indie", "Origins Winner · Woodland", "#a16207", 0, 1, 2),
    ("pf1e", "Pathfinder 1e Core Rulebook", "Pathfinder 1e", "2009-08-13", "2019-08-01", 49.99, 13, "Classic Fantasy", "Paizo d20 Juggernaut", "#b45309", 1, 1, 2),
    ("eclipse_phase", "Eclipse Phase 1st Edition", "Eclipse Phase", "2009-08-15", "2019-08-01", 49.99, 51, "Sci-Fi & Cyberpunk", "Transhuman Horror Sci-Fi", "#0284c7", 1, 1, 2),
    ("fiasco", "Fiasco (Bully Pulpit)", "Fiasco", "2009-10-01", None, 24.99, 48, "OSR & Indie", "GM-less Coen Bros Capers", "#dc2626", 0, 1, 2),
    ("apoc_world", "Apocalypse World", "Apoc. World", "2010-08-01", None, 29.99, 17, "OSR & Indie", "PbtA Indie Pioneer", "#c2410c", 0, 1, 2),
    ("dresden_rpg", "The Dresden Files RPG", "Dresden RPG", "2010-06-15", "2019-01-01", 49.95, 52, "Gothic & Urban", "Urban Fantasy Fate Smash", "#334155", 2, 1, 2),
    ("one_ring_1e", "The One Ring 1e (Cubicle 7)", "One Ring 1e", "2011-08-04", "2019-11-01", 54.99, 30, "Classic Fantasy", "Tolkien Journey Boxed Set", "#15803d", 2, 1, 3),
    ("dcc_rpg", "Dungeon Crawl Classics RPG", "DCC RPG", "2012-05-01", None, 49.99, 19, "OSR & Indie", "Weird Dice Funnel OSR!", "#eab308", 0, 1, 2),
    ("dungeon_world", "Dungeon World", "Dungeon World", "2012-10-01", None, 29.99, 28, "OSR & Indie", "Fantasy PbtA Favorite", "#16a34a", 0, 1, 2),
    ("sw_eote", "Star Wars: Edge of the Empire", "SW: Edge/Emp.", "2013-07-05", None, 59.95, 22, "Sci-Fi & Cyberpunk", "FFG Narrative Dice Hit", "#0284c7", 0, 1, 2),
    ("fate_core", "Fate Core System", "Fate Core", "2013-08-01", None, 25.00, 39, "Universal & Pulp", "Narrative Aspects Engine", "#2563eb", 0, 1, 2),
    # 2014–2026 Modern Boom & Indie Renaissance
    ("dnd5e_phb", "D&D 5e Player's Handbook", "D&D 5e PHB", "2014-08-19", "2024-09-17", 49.95, 1, "Classic Fantasy", "Modern RPG Boom Titan", "#dc2626", 1, 1, 2),
    ("dnd5e_mm", "D&D 5e Monster Manual", "D&D 5e MM", "2014-09-30", "2025-02-18", 49.95, 15, "Classic Fantasy", "5e Bestiary Hardcover", "#b91c1c", 1, 0, 2),
    ("coc7e", "Call of Cthulhu 7th Edition", "Cthulhu 7e", "2014-10-01", None, 54.99, 6, "Horror & Cosmic", "Keeper Rulebook Classic", "#15803d", 0, 1, 2),
    ("strahd", "Curse of Strahd (5e)", "Curse/Strahd", "2016-03-15", None, 49.95, 11, "Horror & Cosmic", "Gothic Horror Campaign", "#7f1d1d", 0, 1, 2),
    ("delta_green", "Delta Green: Agent's Handbook", "Delta Green", "2016-05-01", None, 44.99, 10, "Horror & Cosmic", "ENNIE Gold · Lovecraft Ops", "#065f46", 0, 1, 2),
    ("blades", "Blades in the Dark", "Blades/Dark", "2017-01-30", None, 34.99, 8, "OSR & Indie", "Haunted Heist Indie Hit", "#334155", 0, 1, 2),
    ("tales_loop", "Tales from the Loop RPG", "Tales/Loop", "2017-04-15", None, 44.99, 25, "Sci-Fi & Cyberpunk", "ENNIE Gold · 80s Sci-Fi", "#d97706", 0, 1, 2),
    ("starfinder", "Starfinder Core Rulebook", "Starfinder", "2017-08-17", "2025-08-01", 59.99, 26, "Sci-Fi & Cyberpunk", "Paizo Space Fantasy", "#1d4ed8", 1, 0, 2),
    ("vtm5e", "Vampire: The Masquerade 5th Ed.", "Vampire 5e", "2018-08-02", None, 55.00, 18, "Gothic & Urban", "Hunger Dice Modern WoD", "#881337", 0, 0, 2),
    ("mothership", "Mothership Sci-Fi Horror RPG", "Mothership", "2018-08-15", None, 39.99, 14, "Horror & Cosmic", "ENNIE Gold · Space Horror", "#0f766e", 0, 1, 2),
    ("pf2e", "Pathfinder 2e Core Rulebook", "Pathfinder 2e", "2019-08-01", None, 59.99, 7, "Classic Fantasy", "3-Action Tactical Fantasy", "#d97706", 0, 1, 2),
    ("lancer", "Lancer Core Rulebook", "Lancer", "2019-12-01", None, 55.00, 16, "Tactical & Action", "Tactical Mud-&-Lasers Mecha", "#dc2626", 0, 0, 2),
    ("alien_rpg", "ALIEN The Roleplaying Game", "ALIEN RPG", "2019-12-10", None, 54.99, 17, "Horror & Cosmic", "ENNIE Gold · Stress Dice", "#14532d", 0, 1, 2),
    ("mork_borg", "Mörk Borg", "Mörk Borg", "2020-02-27", None, 39.99, 12, "OSR & Indie", "ENNIE Gold · Doom-Metal OSR", "#eab308", 0, 1, 2),
    ("cp_red", "Cyberpunk RED Core Rulebook", "Cyberpunk RED", "2020-11-14", None, 60.00, 15, "Sci-Fi & Cyberpunk", "Time of the Red Core", "#dc2626", 0, 1, 2),
    ("one_ring_2e", "The One Ring 2nd Edition", "One Ring 2e", "2021-11-01", None, 54.99, 19, "Classic Fantasy", "Free League Middle-earth", "#15803d", 0, 1, 2),
    ("fabula_ultima", "Fabula Ultima TTJRPG", "Fabula Ultima", "2022-09-01", None, 35.00, 20, "Classic Fantasy", "ENNIE Gold · Console JRPG", "#7c3aed", 0, 1, 2),
    ("shadowdark", "Shadowdark RPG", "Shadowdark", "2023-03-01", None, 59.99, 5, "OSR & Indie", "ENNIE Gold · Torch OSR Smash", "#1e293b", 0, 1, 2),
    ("dragonbane", "Dragonbane Core Boxed Set", "Dragonbane", "2023-08-15", None, 49.99, 21, "Classic Fantasy", "Free League Roll-Under Box", "#16a34a", 0, 1, 3),
    ("pirate_borg", "Pirate Borg", "Pirate Borg", "2023-09-01", None, 39.99, 23, "OSR & Indie", "Scurvy-Ridden Borg OSR", "#0284c7", 0, 1, 2),
    ("dnd24_phb", "D&D 2024 Player's Handbook", "D&D '24 PHB", "2024-09-17", None, 49.99, 2, "Classic Fantasy", "50th Anniversary Core!", "#dc2626", 0, 1, 2),
    ("dnd24_dmg", "D&D 2024 Dungeon Master's Guide", "D&D '24 DMG", "2024-11-12", None, 49.99, 9, "Classic Fantasy", "2024 Core Hardcover", "#b91c1c", 0, 0, 2),
    ("dnd25_mm", "D&D 2025 Monster Manual", "D&D '25 MM", "2025-02-18", None, 49.99, 13, "Classic Fantasy", "2025 Core Bestiary", "#991b1b", 0, 0, 2),
    ("daggerheart", "Daggerheart Core Set", "Daggerheart", "2025-05-20", None, 59.99, 4, "Classic Fantasy", "Darrington Press · Hope/Fear", "#7c3aed", 0, 1, 3),
    ("draw_steel", "Draw Steel Heroes Book (MCDM)", "Draw Steel", "2025-08-01", None, 59.99, 16, "Tactical & Action", "MCDM Heroic Tactical Fantasy", "#2563eb", 0, 0, 2),
    ("cosmere_rpg", "Cosmere RPG: Stormlight Handbook", "Cosmere RPG", "2025-10-15", None, 59.99, 14, "Classic Fantasy", "Brandon Sanderson Roshar RPG", "#0284c7", 0, 0, 2),
    ("dh_hopefear", "Daggerheart: Hope & Fear", "DH: Hope/Fear", "2026-08-25", None, 49.99, 18, "Classic Fantasy", "2026 Expansion Hardcover!", "#6d28d9", 0, 0, 2),
]

# Clean RPGGeek /xmlapi2/search?type=rpgitem query hints for flagship titles
# (BGG XML API search breaks on '&', abbreviations like 'D&D'/'AD&D', and edition suffixes.)
CURATED_RPG_SEARCH_HINTS = {
    "odd74": "Dungeons Dragons",
    "tft75": "Tunnels Trolls",
    "empire_petal": "Empire of the Petal Throne",
    "traveller77": "Traveller",
    "adnd1e_mm": "Monster Manual",
    "adnd1e_phb": "Players Handbook",
    "runequest78": "RuneQuest",
    "gamma78": "Gamma World",
    "adnd1e_dmg": "Dungeon Masters Guide",
    "top_secret80": "Top Secret",
    "dnd_bx81": "Dungeons Dragons Basic",
    "coc1e": "Call of Cthulhu",
    "champions81": "Champions",
    "star_front82": "Star Frontiers",
    "dnd_redbox": "Dungeons Dragons Basic Rules",
    "palladium83": "Palladium Role-Playing Game",
    "merp84": "Middle-earth Role Playing",
    "paranoia84": "Paranoia",
    "marvel84": "Marvel Super Heroes",
    "pendragon85": "Pendragon",
    "gurps1e": "GURPS Basic Set",
    "wfrp1e": "Warhammer Fantasy Roleplay",
    "sw_d6": "Star Wars The Roleplaying Game",
    "ars_magica": "Ars Magica",
    "cp2013": "Cyberpunk",
    "adnd2e": "Players Handbook",
    "sr1e": "Shadowrun",
    "cp2020": "Cyberpunk 2020",
    "rifts90": "Rifts",
    "vtm1e": "Vampire The Masquerade",
    "werewolf92": "Werewolf The Apocalypse",
    "sr2e": "Shadowrun",
    "mage93": "Mage The Ascension",
    "earthdawn93": "Earthdawn",
    "planescape": "Planescape Campaign Setting",
    "falkenstein": "Castle Falkenstein",
    "deadlands96": "Deadlands The Weird West",
    "l5r97": "Legend of the Five Rings",
    "gurps3e": "GURPS Basic Set",
    "coc5e": "Call of Cthulhu",
    "sr3e": "Shadowrun",
    "vtm_rev": "Vampire The Masquerade",
    "7th_sea99": "7th Sea Players Guide",
    "dnd3e_phb": "Players Handbook",
    "dnd3e_dmg": "Dungeon Masters Guide",
    "sw_d20": "Star Wars Roleplaying Game",
    "exalted01": "Exalted",
    "burning_wheel": "Burning Wheel",
    "mm_hero": "Mutants Masterminds",
    "savage_worlds": "Savage Worlds",
    "dnd35_phb": "Players Handbook",
    "eberron": "Eberron Campaign Setting",
    "coc6e": "Call of Cthulhu",
    "gurps4e": "GURPS Basic Set Characters",
    "wfrp2e": "Warhammer Fantasy Roleplay",
    "sr4e": "Shadowrun",
    "dark_heresy": "Dark Heresy",
    "dnd4e": "Players Handbook",
    "mouse_guard": "Mouse Guard Roleplaying Game",
    "pf1e": "Pathfinder Roleplaying Game Core Rulebook",
    "eclipse_phase": "Eclipse Phase",
    "fiasco": "Fiasco",
    "apoc_world": "Apocalypse World",
    "dresden_rpg": "Dresden Files Roleplaying Game",
    "one_ring_1e": "The One Ring",
    "dcc_rpg": "Dungeon Crawl Classics",
    "dungeon_world": "Dungeon World",
    "sw_eote": "Star Wars Edge of the Empire",
    "fate_core": "Fate Core System",
    "dnd5e_phb": "Players Handbook",
    "dnd5e_mm": "Monster Manual",
    "coc7e": "Call of Cthulhu Keeper Rulebook",
    "strahd": "Curse of Strahd",
    "delta_green": "Delta Green Agents Handbook",
    "blades": "Blades in the Dark",
    "tales_loop": "Tales from the Loop",
    "starfinder": "Starfinder Core Rulebook",
    "vtm5e": "Vampire The Masquerade",
    "mothership": "Mothership",
    "pf2e": "Pathfinder Core Rulebook",
    "lancer": "Lancer",
    "alien_rpg": "Alien The Roleplaying Game",
    "mork_borg": "Mork Borg",
    "cp_red": "Cyberpunk Red",
    "one_ring_2e": "The One Ring",
    "fabula_ultima": "Fabula Ultima",
    "shadowdark": "Shadowdark",
    "dragonbane": "Dragonbane",
    "pirate_borg": "Pirate Borg",
    "dnd24_phb": "Players Handbook",
    "dnd24_dmg": "Dungeon Masters Guide",
    "dnd25_mm": "Monster Manual",
    "daggerheart": "Daggerheart",
    "draw_steel": "Draw Steel",
    "cosmere_rpg": "Stormlight Handbook",
    "dh_hopefear": "Daggerheart",
}

# Avoid accidentally picking dice sets, GM screens, or soundtrack packs when searching core RPG books
RPG_ACCESSORY_NOISE = (
    "screen", "dice", "miniature", "miniatures", "character sheet",
    "character sheets", "card deck", "spell deck", "map pack", "poster map",
    "soundtrack", "slipcase", "pin set", "stickers", "bookmark", "folder"
)


def http_get_text(url, accept="text/plain", timeout=45):
    req = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept": accept}
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def slug_id(prefix, text, extra=""):
    base = re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")[:28]
    if extra:
        return f"{prefix}_{extra}"
    h = hashlib.md5(text.lower().encode("utf-8")).hexdigest()[:5]
    return f"{prefix}_{base}_{h}" if base else f"{prefix}_{h}"


def strip_diacritics(text):
    return "".join(
        ch for ch in unicodedata.normalize("NFKD", str(text or ""))
        if not unicodedata.combining(ch)
    )


def norm_title(name):
    return re.sub(r"[^a-z0-9]+", "", strip_diacritics(name).lower())


def shorten_title(name, limit=18):
    s = re.sub(r"\s*\([^)]*\)", "", str(name or "")).strip()
    if len(s) <= limit:
        return s
    return s[:limit - 1].rstrip() + "…"


def deterministic_release_date(year, seed_key, kind="bg"):
    """Spread year-only releases across realistic hobby calendar windows (Spring, Gen Con Aug, Essen Oct, Holiday)."""
    y = max(1950, min(2026, int(year)))
    h = int(hashlib.md5(f"{kind}:{seed_key}:{y}".encode("utf-8")).hexdigest()[:8], 16)
    if kind == "bg":
        windows = [
            (2, 15), (3, 18), (4, 12), (5, 20), (6, 15),
            (8, 3), (8, 12), (8, 22),
            (10, 4), (10, 14), (10, 24),
            (11, 10), (11, 22), (12, 1)
        ]
    else:
        windows = [
            (1, 20), (2, 18), (3, 15), (4, 15), (5, 20), (6, 18),
            (7, 18), (8, 5), (8, 18), (9, 15), (10, 15), (11, 12)
        ]
    mo, base_day = windows[h % len(windows)]
    day = min(28, max(1, base_day + ((h >> 8) % 6) - 2))
    return f"{y:04d}-{mo:02d}-{day:02d}"


def classify_bg_genre(name, wd_genre="", year=2015):
    txt = f"{name} {wd_genre}".lower()
    if any(k in txt for k in ["deckbuild", "deck-build", "dominion", "clank", "star realms", "ascension", "aeon's end", "dune: imperium", "hero realms"]):
        return "Deckbuilder", "#a16207"
    if any(k in txt for k in ["space", "galaxy", "mars", "dune", "eclipse", "twilight imperium", "star wars", "sci-fi", "science fiction", "alien", "cyber", "cosmos", "gaia", "moon", "planet", "nebula", "starship", "terraforming"]):
        return "Sci-Fi & Space", "#7c3aed"
    if any(k in txt for k in ["dungeon", "dragon", "gloomhaven", "frosthaven", "heroquest", "descent", "zombicide", "cthulhu", "arkham", "eldritch", "nemesis", "talisman", "betrayal", "mage knight", "blood rage", "oathsworn", "mansions", "monster", "horror", "zombie", "quest", "sword"]):
        return "Dungeon & Ameri", "#991b1b"
    if any(k in txt for k in ["war", "battle", "squad", "axis", "empire", "napoleon", "waterloo", "gettysburg", "struggle", "general", "reich", "command", "memoir", "root", "pax ", "historic", "combat", "tactics", "undanted", "undaunted", "waterloo"]):
        return "War & History", "#b91c1c"
    if any(k in txt for k in ["cooperative", "co-op", "pandemic", "spirit island", "crew", "robinson", "sky team", "hanabi", "forbidden", "flash point", "horrified", "marvel", "lotr", "lord of the rings", "detective", "chronicles of crime", "exit:", "unlock!"]):
        return "Co-Op & Survival", "#0ea5e9"
    if any(k in txt for k in ["party", "word", "codenames", "dixit", "wavelength", "just one", "social", "deduction", "werewolf", "hitler", "avalon", "resistance", "coup", "skull", "decrypto", "telestrations", "monikers", "trivia", "bluff"]):
        return "Party & Social", "#e11d48"
    if any(k in txt for k in ["abstract", "tile", "azul", "cascadia", "patchwork", "hive", "chess", "go ", "crokinole", "sagrada", "splendor", "ticket to ride", "carcassonne", "rail", "family", "cat ", "bird", "garden", "park", "tree", "flower", "nature", "quacks", "calico", "harmonies"]):
        return "Abstract & Family", "#2563eb"
    if year < 1995:
        return "Vintage Classic", "#b45309"
    return "Euro Strategy", "#0f766e"


def classify_rpg_genre(name, wd_genre="", publisher=""):
    txt = f"{name} {wd_genre} {publisher}".lower()
    if any(k in txt for k in ["cthulhu", "horror", "delta green", "mothership", "alien", "strahd", "ravenloft", "chill", "kult", "unknown armies", "fear", "dread", "zombie", "lovecraft", "horror", "vaesen", "ten candles"]):
        return "Horror & Cosmic", "#14532d"
    if any(k in txt for k in ["vampire", "werewolf", "mage:", "wraith", "changeling", "world of darkness", "chronicles of darkness", "dresden", "urban fantasy", "gothic", "monsterhearts", "white wolf", "hunter:"]):
        return "Gothic & Urban", "#881337"
    if any(k in txt for k in ["cyberpunk", "shadowrun", "traveller", "star wars", "star trek", "starfinder", "sci-fi", "science fiction", "space", "eclipse phase", "paranoia", "gamma", "rifts", "mutant", "coriolis", "40,000", "40k", "dark heresy", "rogue trader", "scum", "numenera"]):
        return "Sci-Fi & Cyberpunk", "#0284c7"
    if any(k in txt for k in ["lancer", "mech", "battletech", "mechwarrior", "draw steel", "4th edition", "tactical", "wargame", "gundam", "heavy gear"]):
        return "Tactical & Action", "#dc2626"
    if any(k in txt for k in ["borg", "shadowdark", "blades", "apocalypse", "pbta", "osr", "old-school", "dungeon crawl classics", "dcc", "fiasco", "burning wheel", "mouse guard", "cairn", "knave", "troika", "into the odd", "electric bastionland", "ironsworn", "brindlewood", "labyrinth lord", "lamentations", "swords & wizardry", "indie", "dungeon world", "microscope", "quiet year"]):
        return "OSR & Indie", "#eab308"
    if any(k in txt for k in ["gurps", "savage worlds", "fate ", "hero system", "champions", "mutants & masterminds", "marvel", "dc heroes", "superhero", "deadlands", "7th sea", "falkenstein", "pulp", "spy", "top secret", "james bond", "universal", "generic", "genesys", "cortex", "basic roleplaying"]):
        return "Universal & Pulp", "#475569"
    return "Classic Fantasy", "#b91c1c"


def fetch_latest_bgg_csv():
    """Fetch latest daily ranking CSV from beefsack/bgg-ranking-historicals."""
    csv_url = None
    try:
        listing = json.loads(http_get_text(
            "https://api.github.com/repos/beefsack/bgg-ranking-historicals/contents",
            accept="application/vnd.github+json", timeout=30
        ))
        csv_files = [
            f for f in listing
            if isinstance(f, dict) and str(f.get("name", "")).endswith(".csv")
        ]
        csv_files.sort(key=lambda f: f["name"])
        if csv_files:
            csv_url = csv_files[-1].get("download_url")
            print(f"[BG] Latest BGG snapshot via GitHub API: {csv_files[-1]['name']}")
    except Exception as e:
        print(f"[BG] GitHub API listing warning ({e}); trying direct raw dates...")

    if not csv_url:
        today = datetime.date.today()
        for delta in range(0, 14):
            d = (today - datetime.timedelta(days=delta)).isoformat()
            cand = f"https://raw.githubusercontent.com/beefsack/bgg-ranking-historicals/master/{d}.csv"
            try:
                text = http_get_text(cand, timeout=30)
                if "Name" in text[:200] and "Rank" in text[:200]:
                    print(f"[BG] Direct raw snapshot found: {d}.csv")
                    return text
            except Exception:
                continue
        return None

    return http_get_text(csv_url, timeout=60)


def fetch_wikidata_bg_enrichment():
    """Fetch BGG ID -> {date, genre, publisher, award} from Wikidata SPARQL."""
    query = """
    SELECT ?bggId ?pubDate (SAMPLE(?genreLabel) AS ?gLabel) (SAMPLE(?pubLabel) AS ?pLabel) (COUNT(?award) AS ?awCnt) WHERE {
      ?item wdt:P2339 ?bggId .
      OPTIONAL { ?item wdt:P577 ?pubDate . }
      OPTIONAL { ?item wdt:P136 ?g . ?g rdfs:label ?genreLabel . FILTER(LANG(?genreLabel) = "en") }
      OPTIONAL { ?item wdt:P123 ?p . ?p rdfs:label ?pubLabel . FILTER(LANG(?pubLabel) = "en") }
      OPTIONAL { ?item wdt:P166 ?award . FILTER(?award IN (wd:Q1128609, wd:Q13426321, wd:Q1566039, wd:Q1145708)) }
    } GROUP BY ?bggId ?pubDate
    LIMIT 6500
    """
    url = "https://query.wikidata.org/sparql?format=json&query=" + urllib.parse.quote(query)
    out = {}
    try:
        raw = http_get_text(url, accept="application/sparql-results+json", timeout=45)
        data = json.loads(raw)
        for row in data.get("results", {}).get("bindings", []):
            bid = str(row.get("bggId", {}).get("value", "")).strip()
            if not bid:
                continue
            dt_val = row.get("pubDate", {}).get("value", "")
            iso = dt_val[:10] if len(dt_val) >= 10 and dt_val[4] == "-" else None
            aw = int(row.get("awCnt", {}).get("value", "0") or 0) > 0
            cur = out.get(bid, {})
            if iso and (not cur.get("date") or iso < cur["date"]):
                cur["date"] = iso
            if row.get("gLabel", {}).get("value"):
                cur["genre"] = row["gLabel"]["value"]
            if row.get("pLabel", {}).get("value"):
                cur["pub"] = row["pLabel"]["value"]
            cur["award"] = bool(cur.get("award") or aw)
            out[bid] = cur
        print(f"[BG] Enriched {len(out):,} BGG IDs from Wikidata SPARQL.")
    except Exception as e:
        print(f"[BG] Wikidata enrichment skipped ({e}); continuing with BGG data.")
    return out


def fetch_wikidata_rpgs():
    """
    Fetch top notable tabletop RPGs (Q1643932) from Wikidata SPARQL.
    Uses fast direct P31 queries (avoiding slow unbounded P279* traversal) with
    a lean fallback query so Wikidata timeouts rarely wipe out the 600-book list.
    """
    enriched_query = """
    SELECT ?item ?itemLabel ?sitelinks (MIN(?pubDate) AS ?firstDate)
           (SAMPLE(?genreLabel) AS ?gLabel) (SAMPLE(?pubLabel) AS ?pLabel)
           (SAMPLE(?rpgg) AS ?rpggId) (COUNT(?award) AS ?awCnt)
    WHERE {
      ?item wdt:P31 wd:Q1643932 .
      ?item wikibase:sitelinks ?sitelinks .
      ?item wdt:P577 ?pubDate .
      ?item rdfs:label ?itemLabel . FILTER(LANG(?itemLabel) = "en")
      OPTIONAL { ?item wdt:P136 ?g . ?g rdfs:label ?genreLabel . FILTER(LANG(?genreLabel) = "en") }
      OPTIONAL { ?item wdt:P123 ?p . ?p rdfs:label ?pubLabel . FILTER(LANG(?pubLabel) = "en") }
      OPTIONAL { ?item wdt:P7226 ?rpgg . }
      OPTIONAL { ?item wdt:P166 ?award . }
    }
    GROUP BY ?item ?itemLabel ?sitelinks
    ORDER BY DESC(?sitelinks)
    LIMIT 1000
    """
    lean_query = """
    SELECT ?item ?itemLabel ?sitelinks (MIN(?pubDate) AS ?firstDate) (SAMPLE(?rpgg) AS ?rpggId)
    WHERE {
      ?item wdt:P31 wd:Q1643932 .
      ?item wikibase:sitelinks ?sitelinks .
      ?item wdt:P577 ?pubDate .
      ?item rdfs:label ?itemLabel . FILTER(LANG(?itemLabel) = "en")
      OPTIONAL { ?item wdt:P7226 ?rpgg . }
    }
    GROUP BY ?item ?itemLabel ?sitelinks
    ORDER BY DESC(?sitelinks)
    LIMIT 1000
    """

    for label, query in (("enriched", enriched_query), ("lean fallback", lean_query)):
        url = "https://query.wikidata.org/sparql?format=json&query=" + urllib.parse.quote(query)
        rows = []
        try:
            raw = http_get_text(url, accept="application/sparql-results+json", timeout=55)
            data = json.loads(raw)
            for b in data.get("results", {}).get("bindings", []):
                name = b.get("itemLabel", {}).get("value", "").strip()
                if not name or (name.startswith("Q") and name[1:].isdigit()):
                    continue
                dt_val = b.get("firstDate", {}).get("value", "")
                if len(dt_val) < 4 or not dt_val[:4].isdigit():
                    continue
                yr = int(dt_val[:4])
                if yr < 1974 or yr > 2026:
                    continue
                iso = dt_val[:10] if len(dt_val) >= 10 and dt_val[4] == "-" and dt_val[5:10] != "01-01" else deterministic_release_date(yr, name, "rpg")
                rows.append({
                    "qid": b.get("item", {}).get("value", "").rsplit("/", 1)[-1],
                    "name": name,
                    "year": yr,
                    "date": iso,
                    "sitelinks": int(b.get("sitelinks", {}).get("value", "0") or 0),
                    "genre": b.get("gLabel", {}).get("value", ""),
                    "pub": b.get("pLabel", {}).get("value", ""),
                    "rpgg": b.get("rpggId", {}).get("value", ""),
                    "award": int(b.get("awCnt", {}).get("value", "0") or 0) > 0
                })
            if rows:
                print(f"[RPG] Fetched {len(rows):,} candidate TTRPGs from Wikidata SPARQL ({label}).")
                return rows
        except Exception as e:
            print(f"[RPG] Wikidata SPARQL {label} warning ({e}); trying fallback...")
            time.sleep(2.0)

    print("[RPG] Wikidata SPARQL unavailable; preserving existing catalog + curated RPG backbone.")
    return []


def estimate_bg_msrp_and_size(name, rank, year, genre, rating):
    low = name.lower()
    h = int(hashlib.md5(low.encode("utf-8")).hexdigest()[:6], 16)
    is_big = (
        any(k in low for k in ["gloomhaven", "frosthaven", "twilight imperium", "kingdom death", "oathsworn", "nemesis", "eclipse", "too many bones", "mage knight", "war of the ring", "star wars: rebellion", "blood bowl", "space hulk", "dark tower", "scythe", "ark nova", "terra mystica", "gaia project", "feast for odin", "heroquest", "zombicide", "descent", "mansions of madness", "cuthulu wars", "cthulhu: death may die", "anachrony", "lisboa", "kanban", "on mars"])
        or (genre == "Dungeon & Ameri" and (h % 3 == 0))
        or (genre == "War & History" and (h % 4 == 0))
    )
    if is_big:
        msrp_opts = [69.99, 74.99, 79.99, 89.99, 99.99, 119.99, 139.99]
        idx = min(len(msrp_opts) - 1, (h % len(msrp_opts)))
        return msrp_opts[idx], 4
    if genre == "Party & Social":
        return [19.99, 24.99, 29.99, 34.99][h % 4], 3
    if genre == "Abstract & Family":
        return [24.99, 29.99, 34.99, 39.99, 44.99][h % 5], 3
    if genre == "Deckbuilder":
        return [34.99, 39.99, 44.99, 49.99, 54.99][h % 5], 3
    base_pool = [39.99, 44.99, 49.99, 54.99, 59.99, 64.99]
    if rank <= 150:
        base_pool = [44.99, 49.99, 54.99, 59.99, 64.99, 69.99]
    return base_pool[h % len(base_pool)], 3


def compute_bg_oop_and_scarcity(name, year, rank, rating):
    nl = name.lower().strip()
    if nl in EVERGREEN_BG_NAMES or any(nl.startswith(e + ":") or nl.startswith(e + " (") for e in EVERGREEN_BG_NAMES):
        return None, 0

    h = int(hashlib.md5(f"oop:{nl}:{year}".encode("utf-8")).hexdigest()[:6], 16)
    if year < 1999:
        oop_yr = min(2002, year + 4 + (h % 6))
        oop_date = f"{oop_yr:04d}-01-01"
        if year <= 1989 and (rank <= 600 or rating >= 7.2):
            return oop_date, 3
        if year <= 1994 or rank <= 700:
            return oop_date, 2
        return oop_date, 1

    if rank <= 220:
        return None, 0
    print_span = 5 + (h % 5)
    oop_yr = year + print_span
    if oop_yr <= 2026:
        scarcity = 2 if (rating >= 7.6 and rank <= 650) else 1
        return f"{oop_yr:04d}-06-01", scarcity
    return None, 0


# =====================================================================
# v5.2.1 BGG & RPGGEEK XML API2 COVER ART FETCHER (INCREMENTAL + BATCHED)
# =====================================================================
def compact_geekdo_image(raw_url):
    """Strip https://cf.geekdo-images.com/ into compact 'gk:<path>' token."""
    if not isinstance(raw_url, str):
        return None
    s = raw_url.strip()
    if not s:
        return None
    if s.startswith("gk:"):
        rel = s[3:].lstrip("/")
        return ("gk:" + rel) if rel else None
    for prefix in (GEEKDO_IMG_PREFIX, "http://cf.geekdo-images.com/"):
        if s.startswith(prefix):
            rel = s[len(prefix):].lstrip("/")
            return ("gk:" + rel) if rel else None
    return None


def parse_rpgg_p7226(raw_val):
    """
    Parse Wikidata P7226 (RPGGeek ID) into (endpoint, numeric_id).
    Examples: 'rpgitem/43795' -> ('thing', '43795'), 'rpg/1234' -> ('family', '1234').
    """
    s = str(raw_val or "").strip().lower()
    if not s:
        return None, None
    m_thing = re.match(r"^(?:rpgitem|rpgissue)/(\d+)$", s)
    if m_thing:
        return "thing", m_thing.group(1)
    m_fam = re.match(r"^(?:rpg|rpgfamily|rpgsystem)/(\d+)$", s)
    if m_fam:
        return "family", m_fam.group(1)
    if s.isdigit():
        return "thing", s
    return None, None


def strip_parens(text):
    return re.sub(r"\s*\([^)]*\)", "", str(text or "")).strip()


def clean_search_query(name, row_id=None, is_rpg=False):
    """
    Produce a clean ASCII title query for BGG/RPGGeek XML API2 /search.
    Removes '&' (which breaks BGG search), expands D&D/AD&D abbreviations,
    strips edition/format noise, and applies curated hints for flagship RPGs.
    """
    if is_rpg and row_id and row_id in CURATED_RPG_SEARCH_HINTS:
        return CURATED_RPG_SEARCH_HINTS[row_id]

    q = strip_diacritics(strip_parens(name))
    if is_rpg:
        q = re.sub(r"\bAD&D\b", "Advanced Dungeons Dragons", q, flags=re.I)
        q = re.sub(r"\bD&D\b", "Dungeons Dragons", q, flags=re.I)
        q = re.sub(r"\b(\d+(?:\.\d+)?e)\b", "", q, flags=re.I)
        q = re.sub(r"\b(\d+(?:st|nd|rd|th)\s+ed(?:ition)?\.?)\b", "", q, flags=re.I)
        q = re.sub(r"\b(Core\s+Rulebook|Core\s+Book|Core\s+Set|Boxed\s+Set|Revised|TTJRPG|RPG)\b", "", q, flags=re.I)
    else:
        q = re.sub(r"\b(\d+(?:st|nd|rd|th)\s+ed(?:ition)?\.?)\b", "", q, flags=re.I)

    # Remove ampersands, apostrophes, and punctuation that trip BGG's search parser
    q = q.replace("&", " ").replace("'", "").replace("’", "").replace(":", " ")
    q = re.sub(r"\s+", " ", q).strip(" -–—.,")
    return q or strip_diacritics(str(name or "")).replace("&", " ").strip()


def load_existing_catalog(json_path):
    """
    Load any already-mapped 'gk:<path>' cover tokens AND prior rows from an existing
    data/boardgames.json or data/rpgs.json file so re-runs are incremental,
    tokenless runs preserve existing cover art, and Wikidata outages never shrink catalogs.
    """
    cache = {"by_id": {}, "by_norm": {}, "rows": []}
    if not json_path.exists():
        return cache
    try:
        payload = json.loads(json_path.read_text(encoding="utf-8"))
        for row in payload.get("items") or []:
            if not isinstance(row, list) or len(row) < 13:
                continue
            cache["rows"].append(row)
            if len(row) >= 14:
                tok = compact_geekdo_image(row[13])
                if tok:
                    rid = str(row[0] or "").strip()
                    nk = norm_title(row[1] if len(row) > 1 else "")
                    if rid:
                        cache["by_id"][rid] = tok
                    if nk:
                        cache["by_norm"][nk] = tok
        if cache["by_id"]:
            print(f"[Cache] Loaded {len(cache['by_id']):,} existing cover tokens ({len(cache['rows']):,} rows) from {json_path.name}.")
    except Exception as exc:
        print(f"[Cache] Could not read existing {json_path.name} ({exc}); starting fresh cache.")
    return cache


def parse_geek_xml_images(xml_bytes):
    """Parse <items><item id='...'><thumbnail>/<image> XML into {id: 'gk:<path>'}."""
    out = {}
    root = ET.fromstring(xml_bytes)
    for item in root.findall("item"):
        iid = str(item.attrib.get("id") or "").strip()
        if not iid:
            continue
        thumb_el = item.find("thumbnail")
        img_el = item.find("image")
        tok = compact_geekdo_image(thumb_el.text if thumb_el is not None else "")
        if not tok:
            tok = compact_geekdo_image(img_el.text if img_el is not None else "")
        if tok:
            out[iid] = tok
    return out


def pick_top_search_matches(xml_bytes, target_name, target_year=None, search_query=None, is_rpg=False, limit=3):
    """
    Score and return up to `limit` best numeric item IDs from a BGG XML API2 /search response.
    Returning top-3 candidates lets the batched /thing call pick the highest-ranked match
    that actually has a cover image on cf.geekdo-images.com.
    """
    root = ET.fromstring(xml_bytes)
    q_text = search_query or clean_search_query(target_name, is_rpg=is_rpg)
    target_norm = norm_title(target_name)
    query_norm = norm_title(q_text)
    target_low = str(target_name or "").lower()
    query_words = [w for w in re.findall(r"[a-z0-9]+", q_text.lower()) if len(w) > 1 or w.isdigit()]
    query_word_set = set(query_words)

    scored = []
    seen_ids = set()
    for item in root.findall("item"):
        iid = str(item.attrib.get("id") or "").strip()
        if not iid.isdigit() or iid in seen_ids:
            continue
        seen_ids.add(iid)
        name_el = item.find("name")
        cand_name = (name_el.attrib.get("value") if name_el is not None else "") or ""
        cand_norm = norm_title(cand_name)
        if not cand_norm:
            continue

        score = 0.0
        if cand_norm == target_norm or cand_norm == query_norm:
            score += 100.0
        elif query_norm and (query_norm in cand_norm or cand_norm in query_norm):
            score += 72.0
        else:
            cand_words = set(re.findall(r"[a-z0-9]+", strip_diacritics(cand_name).lower()))
            if query_word_set and cand_words:
                overlap = len(query_word_set & cand_words) / max(1, len(query_word_set))
                score += overlap * 60.0

        # Reward concise core titles over huge supplement subtitles when scores tie
        extra_len = max(0, len(cand_norm) - max(len(query_norm), 1))
        score -= min(15.0, extra_len * 0.25)

        if is_rpg:
            clow = cand_name.lower()
            for noise in RPG_ACCESSORY_NOISE:
                if noise in clow and noise not in target_low:
                    score -= 35.0
                    break

        yr_el = item.find("yearpublished")
        yr_raw = yr_el.attrib.get("value", "") if yr_el is not None else ""
        if target_year and yr_raw.isdigit():
            diff = abs(int(yr_raw) - int(target_year))
            if diff == 0:
                score += 42.0
            elif diff == 1:
                score += 28.0
            elif diff <= 2:
                score += 18.0
            elif diff <= 5:
                score += 8.0
            elif diff >= 15:
                score -= 12.0

        if score >= 28.0:
            scored.append((score, iid))

    scored.sort(key=lambda x: (-x[0], int(x[1])))
    return [iid for _, iid in scored[:limit]]


def pick_best_search_match(xml_bytes, target_name, target_year=None, search_query=None, is_rpg=False):
    hits = pick_top_search_matches(xml_bytes, target_name, target_year, search_query=search_query, is_rpg=is_rpg, limit=1)
    return hits[0] if hits else None


class GeekApiClient:
    """Rate-limited BoardGameGeek XML API2 client (bare domain, Bearer auth)."""

    def __init__(self, token, rate_delay=BGG_RATE_DELAY_SEC):
        self.token = str(token or "").strip()
        self.rate_delay = float(rate_delay)
        self._last_req_ts = 0.0
        self.auth_failed_hosts = set()
        self.request_count = 0

    def enabled_for(self, api_base=BGG_API_BASE):
        host = urllib.parse.urlparse(api_base).netloc.lower()
        return bool(self.token) and (host not in self.auth_failed_hosts)

    @property
    def enabled(self):
        return self.enabled_for(BGG_API_BASE)

    def _headers(self):
        return {
            "Authorization": f"Bearer {self.token}",
            "User-Agent": USER_AGENT,
            "Accept": "application/xml",
        }

    def _pace(self):
        if self._last_req_ts > 0:
            elapsed = time.monotonic() - self._last_req_ts
            if elapsed < self.rate_delay:
                time.sleep(self.rate_delay - elapsed)
        self._last_req_ts = time.monotonic()

    def get_xml_bytes(self, url, max_retries=4):
        host = urllib.parse.urlparse(url).netloc.lower()
        if not self.token or host in self.auth_failed_hosts:
            return None
        for attempt in range(max_retries + 1):
            self._pace()
            self.request_count += 1
            req = urllib.request.Request(url, headers=self._headers())
            try:
                with urllib.request.urlopen(req, timeout=45) as resp:
                    status = getattr(resp, "status", 200)
                    body = resp.read()
                    if status == 202:
                        wait_s = min(30.0, 6.0 * (attempt + 1))
                        print(f"[GeekAPI] HTTP 202 queued; waiting {wait_s:.1f}s before retry...")
                        time.sleep(wait_s)
                        continue
                    return body
            except urllib.error.HTTPError as err:
                if err.code in (401, 403):
                    print(f"[GeekAPI] HTTP {err.code} auth error on host {host} ({url}); disabling host.")
                    self.auth_failed_hosts.add(host)
                    return None
                if err.code in (429, 500, 502, 503, 504) and attempt < max_retries:
                    retry_after = err.headers.get("Retry-After") if err.headers else None
                    try:
                        wait_s = max(self.rate_delay, float(retry_after)) if retry_after else (10.0 * (2 ** attempt))
                    except ValueError:
                        wait_s = 10.0 * (2 ** attempt)
                    wait_s = min(90.0, wait_s)
                    print(f"[GeekAPI] HTTP {err.code}; backing off {wait_s:.1f}s (attempt {attempt + 1}/{max_retries})...")
                    time.sleep(wait_s)
                    continue
                print(f"[GeekAPI] HTTP {err.code} failed for {url}; continuing.")
                return None
            except Exception as exc:
                if attempt < max_retries:
                    wait_s = min(45.0, 8.0 * (attempt + 1))
                    print(f"[GeekAPI] Request warning ({exc}); retrying in {wait_s:.1f}s...")
                    time.sleep(wait_s)
                    continue
                print(f"[GeekAPI] Request failed ({exc}) for {url}; continuing.")
                return None
        return None

    def fetch_images_by_ids(self, api_base, endpoint, ids):
        """Batch /xmlapi2/thing or /xmlapi2/family lookups up to 20 IDs per request."""
        clean_ids = []
        seen = set()
        for raw_id in ids:
            sid = str(raw_id or "").strip()
            if sid.isdigit() and sid not in seen:
                seen.add(sid)
                clean_ids.append(sid)
        results = {}
        if not clean_ids or not self.enabled_for(api_base):
            return results
        total_batches = (len(clean_ids) + BGG_BATCH_SIZE - 1) // BGG_BATCH_SIZE
        for b_idx in range(0, len(clean_ids), BGG_BATCH_SIZE):
            if not self.enabled_for(api_base):
                break
            batch = clean_ids[b_idx:b_idx + BGG_BATCH_SIZE]
            url = f"{api_base}/{endpoint}?id={','.join(batch)}"
            xml_bytes = self.get_xml_bytes(url)
            if not xml_bytes:
                continue
            try:
                parsed = parse_geek_xml_images(xml_bytes)
                results.update(parsed)
            except Exception as exc:
                print(f"[GeekAPI] XML parse warning for {endpoint} batch {b_idx // BGG_BATCH_SIZE + 1}/{total_batches}: {exc}")
            if ((b_idx // BGG_BATCH_SIZE) + 1) % 10 == 0 or (b_idx + BGG_BATCH_SIZE) >= len(clean_ids):
                print(f"[GeekAPI] {endpoint} progress: {min(b_idx + BGG_BATCH_SIZE, len(clean_ids))}/{len(clean_ids)} IDs checked ({len(results)} covers mapped)")
        return results

    def search_top_ids(self, api_base, item_type, name, year=None, row_id=None, is_rpg=False, limit=3):
        """Single-item /xmlapi2/search lookup returning top candidate numeric IDs."""
        if not self.enabled_for(api_base):
            return []
        q = clean_search_query(name, row_id=row_id, is_rpg=is_rpg)
        if not q:
            return []
        url = f"{api_base}/search?type={urllib.parse.quote(item_type)}&query={urllib.parse.quote_plus(q)}"
        xml_bytes = self.get_xml_bytes(url)
        if not xml_bytes:
            return []
        try:
            return pick_top_search_matches(xml_bytes, name, year, search_query=q, is_rpg=is_rpg, limit=limit)
        except Exception as exc:
            print(f"[GeekAPI] Search XML parse warning for '{name}' (q='{q}'): {exc}")
            return []


def apply_cover_tokens(rows, cover_by_id, existing_cache):
    """Attach optional compact 'gk:<path>' token at index 13 without touching indices 0..12."""
    mapped = 0
    for row in rows:
        rid = str(row[0])
        nk = norm_title(row[1])
        tok = cover_by_id.get(rid) or existing_cache["by_id"].get(rid) or existing_cache["by_norm"].get(nk)
        tok = compact_geekdo_image(tok)
        if len(row) > 13:
            del row[13:]
        if tok:
            row.append(tok)
            mapped += 1
    return mapped


def build_boardgames(geek_client=None):
    out_path = DATA_DIR / "boardgames.json"
    existing_cache = load_existing_catalog(out_path)
    wd_map = fetch_wikidata_bg_enrichment()
    csv_text = fetch_latest_bgg_csv()

    items_by_norm = {}
    final_rows = []
    bgg_id_by_row_id = {}
    curated_ids = set()

    # 1. Seed curated classics & pre-1999 grails first so their exact dates/scarcity always win
    for row in CURATED_BG:
        r_copy = list(row)
        nk = norm_title(r_copy[1])
        items_by_norm[nk] = r_copy
        final_rows.append(r_copy)
        curated_ids.add(r_copy[0])

    # 2. Parse BGG historical ranking CSV up to TARGET_BG_COUNT
    csv_by_norm = {}
    if csv_text:
        reader = csv.DictReader(io.StringIO(csv_text))
        parsed = []
        for r in reader:
            rl = {str(k).strip().lower(): (v.strip() if isinstance(v, str) else "") for k, v in r.items() if k}
            bgg_id = rl.get("id", "")
            name = rl.get("name", "")
            yr_s = rl.get("year", "")
            rk_s = rl.get("rank", "")
            avg_s = rl.get("average", "")
            if not name or not rk_s.isdigit():
                continue
            rank = int(rk_s)
            if rank <= 0:
                continue
            try:
                year = int(yr_s)
            except Exception:
                continue
            if year < 1950 or year > 2026:
                continue
            try:
                avg = float(avg_s)
            except Exception:
                avg = 7.0
            parsed.append((rank, bgg_id, name, year, avg))

        parsed.sort(key=lambda x: x[0])
        print(f"[BG] Parsed {len(parsed):,} ranked games from BGG CSV.")

        for rank, bgg_id, name, year, _avg in parsed:
            if not bgg_id.isdigit():
                continue
            cnk = norm_title(name)
            if cnk:
                csv_by_norm.setdefault(cnk, []).append((rank, bgg_id, year))

        for rank, bgg_id, name, year, avg in parsed:
            if len(final_rows) >= TARGET_BG_COUNT:
                break
            nk = norm_title(name)
            if nk in items_by_norm:
                items_by_norm[nk][6] = rank
                if bgg_id.isdigit():
                    bgg_id_by_row_id[items_by_norm[nk][0]] = bgg_id
                continue

            wd = wd_map.get(bgg_id, {})
            date_iso = wd.get("date")
            if not date_iso or date_iso.endswith("-01-01") or int(date_iso[:4]) != year:
                date_iso = deterministic_release_date(year, bgg_id or name, "bg")
            genre, accent = classify_bg_genre(name, wd.get("genre", ""), year)
            msrp, size = estimate_bg_msrp_and_size(name, rank, year, genre, avg)
            oop_date, scarcity = compute_bg_oop_and_scarcity(name, year, rank, avg)
            award = 1 if wd.get("award") else 0
            pub = wd.get("pub", "")
            sub_parts = [f"BGG #{rank}", genre]
            if award:
                sub_parts.insert(0, "🏅 Award")
            elif pub and len(pub) <= 20:
                sub_parts.append(pub)
            sub = " · ".join(sub_parts[:3])

            rid = f"bgg_{bgg_id}" if bgg_id else slug_id("bg", name)
            row = [
                rid,
                name,
                shorten_title(name, 18),
                date_iso,
                oop_date,
                msrp,
                rank,
                genre,
                sub,
                accent,
                scarcity,
                award,
                size
            ]
            if bgg_id.isdigit():
                bgg_id_by_row_id[rid] = bgg_id
            items_by_norm[nk] = row
            final_rows.append(row)
    elif len(existing_cache["rows"]) > len(final_rows):
        # Preserve existing board games if GitHub CSV fetch ever hiccups
        for prev in existing_cache["rows"]:
            if len(final_rows) >= TARGET_BG_COUNT:
                break
            nk = norm_title(prev[1])
            if nk and nk not in items_by_norm:
                row = list(prev[:13])
                items_by_norm[nk] = row
                final_rows.append(row)
        print(f"[BG] Preserved {len(final_rows):,} board games from existing cache.")

    # Match any remaining curated BG entries against the full CSV index
    for row in final_rows:
        rid = row[0]
        if rid in bgg_id_by_row_id:
            continue
        m_id = re.match(r"^bgg_(\d+)$", rid)
        if m_id:
            bgg_id_by_row_id[rid] = m_id.group(1)
            continue
        row_yr = int(str(row[3])[:4]) if len(str(row[3])) >= 4 and str(row[3])[:4].isdigit() else None
        for cand_key in (norm_title(row[1]), norm_title(strip_parens(row[1])), norm_title(row[2])):
            hits = csv_by_norm.get(cand_key)
            if not hits:
                continue
            if row_yr:
                yr_hits = [h for h in hits if abs(h[2] - row_yr) <= 2]
                best = yr_hits[0] if yr_hits else hits[0]
            else:
                best = hits[0]
            bgg_id_by_row_id[rid] = best[1]
            break

    final_rows.sort(key=lambda x: (x[6] if x[6] else 9999, x[3]))

    # 3. Incremental BGG XML API2 cover fetch (batched 20 IDs/request when BGG_API_TOKEN is set)
    cover_by_id = {}
    if geek_client and geek_client.enabled_for(BGG_API_BASE):
        missing_with_id = []
        missing_no_id = []
        for row in final_rows:
            rid = row[0]
            nk = norm_title(row[1])
            if existing_cache["by_id"].get(rid) or existing_cache["by_norm"].get(nk):
                continue
            if rid in bgg_id_by_row_id:
                missing_with_id.append((rid, bgg_id_by_row_id[rid]))
            else:
                missing_no_id.append(row)

        if missing_with_id:
            print(f"[BG] Fetching BGG covers for {len(missing_with_id):,} uncached board games in batches of {BGG_BATCH_SIZE}...")
            id_to_img = geek_client.fetch_images_by_ids(BGG_API_BASE, "thing", [bid for _, bid in missing_with_id])
            for rid, bid in missing_with_id:
                if bid in id_to_img:
                    cover_by_id[rid] = id_to_img[bid]

        if missing_no_id and geek_client.enabled_for(BGG_API_BASE) and MAX_BG_FALLBACK_SEARCHES > 0:
            missing_no_id.sort(key=lambda x: (0 if x[0] in curated_ids else 1, x[6] if x[6] else 9999))
            search_slice = missing_no_id[:MAX_BG_FALLBACK_SEARCHES]
            print(f"[BG] Running fallback BGG search for {len(search_slice)} unmapped board games (cap {MAX_BG_FALLBACK_SEARCHES})...")
            discovered = []
            for row in search_slice:
                if not geek_client.enabled_for(BGG_API_BASE):
                    break
                yr = int(str(row[3])[:4]) if len(str(row[3])) >= 4 and str(row[3])[:4].isdigit() else None
                cand_ids = geek_client.search_top_ids(BGG_API_BASE, "boardgame", row[1], yr, row_id=row[0], is_rpg=False, limit=3)
                if cand_ids:
                    discovered.append((row[0], cand_ids))
            if discovered and geek_client.enabled_for(BGG_API_BASE):
                all_cands = [cid for _, cids in discovered for cid in cids]
                id_to_img = geek_client.fetch_images_by_ids(BGG_API_BASE, "thing", all_cands)
                for rid, cids in discovered:
                    for cid in cids:
                        if cid in id_to_img:
                            cover_by_id[rid] = id_to_img[cid]
                            break

    mapped_cnt = apply_cover_tokens(final_rows, cover_by_id, existing_cache)
    payload = {
        "builtAt": datetime.date.today().isoformat(),
        "source": "beefsack/bgg-ranking-historicals + Wikidata CC0 + BoardGameGeek XML API2 + Curated Vintage Classics",
        "tabletopArt": mapped_cnt > 0,
        "count": len(final_rows),
        "mappedCovers": mapped_cnt,
        "schema": ["id", "name", "short", "date", "oopDate", "msrp", "rank", "genre", "sub", "accent", "scarcity", "award", "size", "img"],
        "items": final_rows
    }
    out_path.write_text(json.dumps(payload, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    print(f"[BG] Wrote {len(final_rows):,} board games ({mapped_cnt:,} with cover art) -> {out_path} ({out_path.stat().st_size:,} bytes)")
    return len(final_rows)


def build_rpgs(geek_client=None):
    out_path = DATA_DIR / "rpgs.json"
    existing_cache = load_existing_catalog(out_path)
    wd_rows = fetch_wikidata_rpgs()

    items_by_norm = {}
    final_rows = []
    rpgg_ref_by_row_id = {}
    curated_ids = set()

    # 1. Seed curated 1974–2026 RPG backbone first
    for row in CURATED_RPG:
        r_copy = list(row)
        nk = norm_title(r_copy[1])
        items_by_norm[nk] = r_copy
        final_rows.append(r_copy)
        curated_ids.add(r_copy[0])

    # Map any Wikidata P7226 IDs onto curated entries when titles match cleanly
    wd_rpgg_by_norm = {}
    for w in wd_rows:
        if w.get("rpgg"):
            wnk = norm_title(w["name"])
            if wnk and wnk not in wd_rpgg_by_norm:
                wd_rpgg_by_norm[wnk] = w["rpgg"]
    for row in final_rows:
        for cand_key in (norm_title(row[1]), norm_title(strip_parens(row[1]))):
            if cand_key in wd_rpgg_by_norm:
                rpgg_ref_by_row_id[row[0]] = wd_rpgg_by_norm[cand_key]
                break

    # 2. Fill up to TARGET_RPG_COUNT from Wikidata Q1643932 sorted by Wikipedia notability
    rank_cursor = len(final_rows) + 1
    if wd_rows:
        for w in wd_rows:
            if len(final_rows) >= TARGET_RPG_COUNT:
                break
            name = w["name"]
            low = name.lower()
            if any(bad in low for bad in ["list of ", "category:", "video game", "edition)", "editions of "]):
                continue
            nk = norm_title(name)
            if not nk or nk in items_by_norm:
                continue
            if nk in {"dungeonsanddragons", "pathfinderroleplayinggame", "callofcthulhu", "shadowrun", "vampirethemasquerade", "cyberpunk", "gurps", "traveller", "warhammerfantasyroleplay"}:
                continue

            yr = w["year"]
            genre, accent = classify_rpg_genre(name, w.get("genre", ""), w.get("pub", ""))
            h = int(hashlib.md5(f"rpg:{nk}:{yr}".encode("utf-8")).hexdigest()[:6], 16)
            msrp_pool = [24.99, 29.99, 34.99, 39.99, 44.99, 49.99, 54.99]
            if yr < 1995:
                msrp = [22.95, 24.95, 27.95, 29.95, 32.95][h % 5]
            elif yr < 2010:
                msrp = [29.95, 32.95, 34.95, 39.95, 44.95][h % 5]
            else:
                msrp = msrp_pool[h % len(msrp_pool)]

            size = 3 if ("box" in low or "starter set" in low or "boxed" in low) else 2

            oop_date = None
            scarcity = 0
            if yr < 1999:
                oop_yr = min(2003, yr + 5 + (h % 6))
                oop_date = f"{oop_yr:04d}-01-01"
                scarcity = 3 if (yr <= 1986 and w["sitelinks"] >= 8) else (2 if yr <= 1993 or w["sitelinks"] >= 6 else 1)
            elif yr <= 2015:
                oop_yr = yr + 6 + (h % 5)
                if oop_yr <= 2025:
                    oop_date = f"{oop_yr:04d}-06-01"
                    scarcity = 2 if w["sitelinks"] >= 8 else 1

            pub = w.get("pub", "")
            sub_parts = [genre]
            if w.get("award"):
                sub_parts.insert(0, "🏅 Award")
            if pub and len(pub) <= 22:
                sub_parts.append(pub)
            elif yr < 1999:
                sub_parts.append("Vintage Print")
            sub = " · ".join(sub_parts[:2])

            rid = f"wd_{w['qid'].lower()}" if w.get("qid") else slug_id("rpg", name)
            row = [
                rid,
                name,
                shorten_title(name, 18),
                w["date"],
                oop_date,
                msrp,
                rank_cursor,
                genre,
                sub,
                accent,
                scarcity,
                1 if w.get("award") else 0,
                size
            ]
            if w.get("rpgg"):
                rpgg_ref_by_row_id[rid] = w["rpgg"]
            items_by_norm[nk] = row
            final_rows.append(row)
            rank_cursor += 1
    elif len(existing_cache["rows"]) > len(final_rows):
        # Guard: never shrink the RPG catalog back to 96 if Wikidata SPARQL had a transient outage
        for prev in existing_cache["rows"]:
            if len(final_rows) >= TARGET_RPG_COUNT:
                break
            nk = norm_title(prev[1])
            if nk and nk not in items_by_norm:
                row = list(prev[:13])
                items_by_norm[nk] = row
                final_rows.append(row)
        print(f"[RPG] Preserved {len(final_rows):,} RPGs from existing rpgs.json cache.")

    final_rows.sort(key=lambda x: (x[6] if x[6] else 9999, x[3]))

    # 3. Incremental RPGGeek cover fetch via unified boardgamegeek.com/xmlapi2
    cover_by_id = {}
    if geek_client and geek_client.enabled_for(RPGG_API_BASE):
        thing_pairs = []
        family_pairs = []
        for row in final_rows:
            rid = row[0]
            nk = norm_title(row[1])
            if existing_cache["by_id"].get(rid) or existing_cache["by_norm"].get(nk):
                continue
            ep, num_id = parse_rpgg_p7226(rpgg_ref_by_row_id.get(rid, ""))
            if ep == "thing" and num_id:
                thing_pairs.append((rid, num_id))
            elif ep == "family" and num_id:
                family_pairs.append((rid, num_id))

        if thing_pairs and geek_client.enabled_for(RPGG_API_BASE):
            print(f"[RPG] Fetching /thing covers for {len(thing_pairs)} P7226 RPG item IDs...")
            t_imgs = geek_client.fetch_images_by_ids(RPGG_API_BASE, "thing", [nid for _, nid in thing_pairs])
            for rid, nid in thing_pairs:
                if nid in t_imgs:
                    cover_by_id[rid] = t_imgs[nid]

        if family_pairs and geek_client.enabled_for(RPGG_API_BASE):
            print(f"[RPG] Fetching /family covers for {len(family_pairs)} P7226 RPG family IDs...")
            f_imgs = geek_client.fetch_images_by_ids(RPGG_API_BASE, "family", [nid for _, nid in family_pairs])
            for rid, nid in family_pairs:
                if nid in f_imgs:
                    cover_by_id[rid] = f_imgs[nid]

        # Fallback search for remaining unmapped RPGs (curated flagships first, then top ranks)
        still_missing = []
        for row in final_rows:
            rid = row[0]
            nk = norm_title(row[1])
            if rid in cover_by_id or existing_cache["by_id"].get(rid) or existing_cache["by_norm"].get(nk):
                continue
            still_missing.append(row)

        if still_missing and geek_client.enabled_for(RPGG_API_BASE) and MAX_RPG_FALLBACK_SEARCHES > 0:
            still_missing.sort(key=lambda x: (0 if x[0] in curated_ids else 1, x[6] if x[6] else 9999))
            search_slice = still_missing[:MAX_RPG_FALLBACK_SEARCHES]
            print(f"[RPG] Searching boardgamegeek.com/xmlapi2 (type=rpgitem) for {len(search_slice)}/{len(still_missing)} unmapped RPGs (cap {MAX_RPG_FALLBACK_SEARCHES})...")
            discovered = []
            for idx, row in enumerate(search_slice, 1):
                if not geek_client.enabled_for(RPGG_API_BASE):
                    break
                yr = int(str(row[3])[:4]) if len(str(row[3])) >= 4 and str(row[3])[:4].isdigit() else None
                cand_ids = geek_client.search_top_ids(
                    RPGG_API_BASE, "rpgitem", row[1], yr, row_id=row[0], is_rpg=True, limit=3
                )
                if cand_ids:
                    discovered.append((row[0], cand_ids))
                if idx % 20 == 0 or idx == len(search_slice):
                    print(f"[RPG] Search progress: {idx}/{len(search_slice)} titles queried ({len(discovered)} matched candidates)")

            if discovered and geek_client.enabled_for(RPGG_API_BASE):
                all_cands = [cid for _, cids in discovered for cid in cids]
                print(f"[RPG] Batch-fetching /thing covers for {len(all_cands)} RPG candidate IDs across {len(discovered)} titles...")
                d_imgs = geek_client.fetch_images_by_ids(RPGG_API_BASE, "thing", all_cands)
                for rid, cids in discovered:
                    for cid in cids:
                        if cid in d_imgs:
                            cover_by_id[rid] = d_imgs[cid]
                            break
                print(f"[RPG] Newly mapped {len(cover_by_id)} RPG book covers!")

    mapped_cnt = apply_cover_tokens(final_rows, cover_by_id, existing_cache)
    payload = {
        "builtAt": datetime.date.today().isoformat(),
        "source": "Wikidata CC0 (Q1643932) + BoardGameGeek/RPGGeek XML API2 + Curated 1974–2026 Flagship RPG Catalog",
        "tabletopArt": mapped_cnt > 0,
        "count": len(final_rows),
        "mappedCovers": mapped_cnt,
        "schema": ["id", "name", "short", "date", "oopDate", "msrp", "rank", "genre", "sub", "accent", "scarcity", "award", "size", "img"],
        "items": final_rows
    }
    out_path.write_text(json.dumps(payload, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    print(f"[RPG] Wrote {len(final_rows):,} tabletop RPGs ({mapped_cnt:,} with cover art) -> {out_path} ({out_path.stat().st_size:,} bytes)")
    return len(final_rows)


def run_sample_verification():
    """Verify v5.2.1 unified BGG/RPGGeek XML API2 tokens, XML parsing, RPG hints, and cache."""
    assert USER_AGENT == "CardShopSimCatalog/5.2", f"Unexpected User-Agent: {USER_AGENT}"
    assert BGG_API_BASE == "https://boardgamegeek.com/xmlapi2"
    assert RPGG_API_BASE == "https://boardgamegeek.com/xmlapi2"
    assert "www." not in BGG_API_BASE and "www." not in RPGG_API_BASE

    # 1. Compact gk:<path> token conversion
    sample_url = "https://cf.geekdo-images.com/x3zxjr-Vw5iU4yDPg70Jgw__thumb/img/o18mixj3/pic3490053.jpg"
    tok = compact_geekdo_image(sample_url)
    assert tok == "gk:x3zxjr-Vw5iU4yDPg70Jgw__thumb/img/o18mixj3/pic3490053.jpg", tok
    assert compact_geekdo_image(tok) == tok
    assert compact_geekdo_image("https://example.com/other.jpg") is None

    # 2. P7226 parsing
    assert parse_rpgg_p7226("rpgitem/43795") == ("thing", "43795")
    assert parse_rpgg_p7226("rpg/1234") == ("family", "1234")
    assert parse_rpgg_p7226("rpgsystem/99") == ("family", "99")
    assert parse_rpgg_p7226("") == (None, None)

    # 3. Clean RPG search queries (no ampersands, diacritics stripped, curated hints active)
    assert "&" not in clean_search_query("Dungeons & Dragons (1974 White Box)", row_id="odd74", is_rpg=True)
    assert clean_search_query("Mörk Borg", row_id="mork_borg", is_rpg=True) == "Mork Borg"
    assert clean_search_query("D&D 5e Player's Handbook", row_id="dnd5e_phb", is_rpg=True) == "Players Handbook"
    assert "&" not in clean_search_query("Tunnels & Trolls (1975)", is_rpg=True)

    # 4. XML parsing (prefers <thumbnail>, falls back to <image>)
    sample_xml = b"""<?xml version="1.0" encoding="utf-8"?>
    <items>
      <item type="boardgame" id="13">
        <thumbnail>https://cf.geekdo-images.com/W3Bsga_uLP9kO91gZ7H8yw__thumb/img/abc/pic2419375.jpg</thumbnail>
        <image>https://cf.geekdo-images.com/W3Bsga_uLP9kO91gZ7H8yw__original/img/xyz/pic2419375.jpg</image>
      </item>
      <item type="rpgitem" id="43795">
        <thumbnail></thumbnail>
        <image>https://cf.geekdo-images.com/rpg123__original/img/cover/pic999.jpg</image>
      </item>
    </items>"""
    parsed_imgs = parse_geek_xml_images(sample_xml)
    assert parsed_imgs["13"] == "gk:W3Bsga_uLP9kO91gZ7H8yw__thumb/img/abc/pic2419375.jpg"
    assert parsed_imgs["43795"] == "gk:rpg123__original/img/cover/pic999.jpg"

    # 5. Search match scoring (year precision + accessory noise penalty + top-3 ordering)
    search_xml = b"""<?xml version="1.0" encoding="utf-8"?>
    <items>
      <item type="rpgitem" id="99999"><name value="Call of Cthulhu Dice Set"/><yearpublished value="2014"/></item>
      <item type="rpgitem" id="88888"><name value="Call of Cthulhu Keeper Screen"/><yearpublished value="2014"/></item>
      <item type="rpgitem" id="144517"><name value="Call of Cthulhu Keeper Rulebook"/><yearpublished value="2014"/></item>
      <item type="rpgitem" id="55555"><name value="Call of Cthulhu"/><yearpublished value="1981"/></item>
    </items>"""
    top_hits = pick_top_search_matches(search_xml, "Call of Cthulhu 7th Edition", 2014, search_query="Call of Cthulhu Keeper Rulebook", is_rpg=True, limit=3)
    assert top_hits[0] == "144517", top_hits

    phb_xml = b"""<?xml version="1.0" encoding="utf-8"?>
    <items>
      <item type="rpgitem" id="1001"><name value="Player's Handbook"/><yearpublished value="1978"/></item>
      <item type="rpgitem" id="1002"><name value="Player's Handbook"/><yearpublished value="1989"/></item>
      <item type="rpgitem" id="1003"><name value="Player's Handbook"/><yearpublished value="2014"/></item>
    </items>"""
    assert pick_best_search_match(phb_xml, "AD&D 1st Ed. Player's Handbook", 1978, search_query="Players Handbook", is_rpg=True) == "1001"
    assert pick_best_search_match(phb_xml, "AD&D 2nd Edition Core Book (1989)", 1989, search_query="Players Handbook", is_rpg=True) == "1002"
    assert pick_best_search_match(phb_xml, "D&D 5e Player's Handbook", 2014, search_query="Players Handbook", is_rpg=True) == "1003"

    # 6. Tokenless preservation + non-mutating indices 0..12
    sample_rows = [list(CURATED_BG[0]), list(CURATED_BG[1])]
    fake_cache = {"by_id": {CURATED_BG[0][0]: tok}, "by_norm": {}, "rows": []}
    mapped = apply_cover_tokens(sample_rows, {}, fake_cache)
    assert mapped == 1
    assert len(sample_rows[0]) == 14 and sample_rows[0][13] == tok
    assert sample_rows[0][:13] == list(CURATED_BG[0])
    assert len(sample_rows[1]) == 13
    print("TABLETOP SAMPLE OK! All unified BGG/RPGGeek XML API2, RPG hint, and cache assertions passed.")


def main():
    parser = argparse.ArgumentParser(description="Build Card Shop Sim Board Games & TTRPGs JSON catalog")
    parser.add_argument("--sample", action="store_true", help="Verify XML API2 parsing, gk: encoding, and cache logic without building data/")
    args = parser.parse_args()
    if args.sample:
        run_sample_verification()
        return

    token = os.environ.get("BGG_API_TOKEN", "").strip()
    geek_client = GeekApiClient(token) if token else None
    if geek_client:
        print(f"[GeekAPI] BGG_API_TOKEN detected; enabling unified BGG + RPGGeek cover fetch on boardgamegeek.com/xmlapi2 ({BGG_RATE_DELAY_SEC}s pacing, batch={BGG_BATCH_SIZE}).")
    else:
        print("[GeekAPI] BGG_API_TOKEN not set; preserving any existing gk: cover tokens cleanly.")

    bg_n = build_boardgames(geek_client)
    rpg_n = build_rpgs(geek_client)
    req_note = f" ({geek_client.request_count} Geek API requests)" if geek_client else ""
    print(f"Done! Built {bg_n:,} Board Games + {rpg_n:,} Tabletop RPGs{req_note}.")


if __name__ == "__main__":
    main()
