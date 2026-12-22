#!/usr/bin/env python3
"""
Card Shop Sim v5.1 — Full Pokémon & MTG Catalog Builder (with WebP Card Art + MTG Combat Data)
Generates compact lazy-loaded JSON files in data/ for GitHub Pages.
100% backward compatible with v2.0–v5.0 index.html:
- MTG rows: [num, name, rar, col, usd, foil_val, play_arr, optional img_ref]
- Pokémon rows: [num, name, rar, type, price, optional rev_price_or_0, optional img_ref]
Uses only Python stdlib (no pip installs required).
"""
import argparse
import datetime
import gzip
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
SETS_DIR = DATA_DIR / "sets"
TODAY = datetime.date.today().isoformat()

HEADERS = {
    "User-Agent": "CardShopSimCatalog/5.1",
    "Accept": "application/json",
}

SCRYFALL_THUMB_PREFIX = "https://cards.scryfall.io/thumb/"
SCRYFALL_GRID_PREFIX = "https://cards.scryfall.io/grid/"
TCGDEX_API_BASE = "https://api.tcgdex.net/v2/en"
TCGDEX_ASSET_PREFIX = "https://assets.tcgdex.net/"

# Skip specialty non-standard draft_innovation boxes (Jumpstart, Mystery, Game Night)
MTG_SKIP_CODES = {
    "jmp", "j22", "j25", "j21", "mb1", "mb2", "cmb1", "cmb2",
    "gn2", "gn3", "gnt", "plst", "da1", "unk", "e02", "pca",
    "pc2", "hop", "arc", "e01", "ced", "cei", "30a", "sum",
}

MTG_ACCENTS = {
    "core": ("#2563eb", "#60a5fa"),
    "expansion": ("#7c3aed", "#f59e0b"),
    "masters": ("#b45309", "#facc15"),
    "draft_innovation": ("#0f766e", "#14b8a6"),
}

PK_SERIES_ACCENTS = {
    "Base": ("#dc2626", "#fbbf24"),
    "Gym": ("#b91c1c", "#f97316"),
    "Neo": ("#1d4ed8", "#38bdf8"),
    "E-Card": ("#0f766e", "#34d399"),
    "EX": ("#7c3aed", "#ec4899"),
    "Diamond & Pearl": ("#2563eb", "#94a3b8"),
    "Platinum": ("#475569", "#eab308"),
    "HeartGold & SoulSilver": ("#ca8a04", "#94a3b8"),
    "Black & White": ("#1e293b", "#64748b"),
    "XY": ("#2563eb", "#ef4444"),
    "Sun & Moon": ("#ea580c", "#6366f1"),
    "Sword & Shield": ("#4f46e5", "#06b6d4"),
    "Scarlet & Violet": ("#e11d48", "#8b5cf6"),
    "Mega Evolution": ("#059669", "#f59e0b"),
}

PK_TYPE_MAP = {
    "Grass": "G", "Fire": "R", "Water": "W", "Lightning": "L",
    "Psychic": "P", "Fighting": "F", "Darkness": "D", "Metal": "M",
    "Dragon": "N", "Fairy": "P", "Colorless": "C",
}

PK_ICON_BOOSTS = {
    "charizard": 3.4, "umbreon": 3.1, "pikachu": 2.3, "rayquaza": 2.5,
    "lugia": 2.6, "mew": 2.1, "mewtwo": 2.1, "gengar": 2.2,
    "dragonite": 1.9, "blastoise": 2.0, "venusaur": 1.9, "espeon": 1.9,
    "sylveon": 1.9, "giratina": 2.2, "latias": 2.0, "latios": 1.9,
    "snorlax": 1.8, "gyarados": 1.8, "gardevoir": 1.7, "greninja": 1.8,
    "eevee": 1.7, "vaporeon": 1.6, "jolteon": 1.6, "flareon": 1.6,
    "glaceon": 1.6, "leafeon": 1.6, "ho-oh": 1.8, "tyranitar": 1.8,
    "lucario": 1.7, "mimikyu": 1.7, "alakazam": 1.6, "zapdos": 1.6,
    "articuno": 1.5, "moltres": 1.5, "suicune": 1.6, "entei": 1.5,
    "raikou": 1.5, "darkrai": 1.5, "celebi": 1.6, "kyogre": 1.6,
    "groudon": 1.6, "arceus": 1.7, "dialga": 1.6, "palkia": 1.6,
    "reshiram": 1.6, "zekrom": 1.6, "lillie": 2.0, "cynthia": 1.7,
    "erika": 1.5, "misty": 1.7, "sabrina": 1.7, "n": 1.6,
}

# Bitmask for the 13 MTG combat keywords supported by the Draft Battle Arena
MTG_KW_BITS = {
    "flying": 1,
    "reach": 2,
    "first strike": 4,
    "deathtouch": 8,
    "lifelink": 16,
    "trample": 32,
    "haste": 64,
    "vigilance": 128,
    "menace": 256,
    "defender": 512,
    "hexproof": 1024,
    "shroud": 1024,
    "ward": 1024,
    "indestructible": 2048,
    "double strike": 4096,
}

WORD_NUMS = {
    "a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4,
    "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
}


def fetch_json(url: str):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def download_file(url: str, dest: Path):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=180) as resp, open(dest, "wb") as f:
        shutil.copyfileobj(resp, f)


def det_unit(seed: str) -> float:
    h = int(hashlib.md5(seed.encode("utf-8")).hexdigest()[:8], 16)
    return h / 0xFFFFFFFF


def safe_float(val, default=0.0) -> float:
    try:
        return float(val) if val is not None else default
    except (TypeError, ValueError):
        return default


def sort_num_key(num_str: str):
    m = re.match(r"^(\D*)(\d+)(.*)$", str(num_str))
    if m:
        return (m.group(1), int(m.group(2)), m.group(3))
    return ("zzz", 999999, str(num_str))


def parse_small_num(tok: str, default: int = 1) -> int:
    t = (tok or "").strip().lower()
    if t.isdigit():
        return int(t)
    return WORD_NUMS.get(t, default)


# =====================================================================
# 1. MAGIC: THE GATHERING (Scryfall Sets + Default Cards + Combat Stats)
# =====================================================================
def mtg_era(set_obj: dict) -> str:
    year = int((set_obj.get("released_at") or "2000")[:4])
    stype = set_obj.get("set_type", "expansion")
    code = set_obj.get("code", "")
    if stype == "masters":
        return "mtg_masters"
    if year < 1999 or code in (
        "lea", "leb", "2ed", "3ed", "4ed", "5ed", "usg", "tmp", "sth", "exo",
        "mir", "vis", "wth", "ice", "all", "hom", "fem", "drk", "leg", "atq", "arn"
    ):
        return "mtg_early"
    if year < 2008 or code in (
        "ulg", "uds", "6ed", "mmq", "nem", "pcy", "inv", "pls", "apc", "7ed",
        "ody", "tor", "jud", "ons", "lgn", "scg", "8ed", "mrd", "dst", "5dn",
        "chk", "bok", "sok", "9ed", "rav", "gpt", "dis", "csp", "tsp", "plc",
        "fut", "10e", "lrw", "mor", "shm", "eve"
    ):
        return "mtg_foil"
    if code in ("isd", "dka", "soi", "emn", "mid", "vow", "inr"):
        return "mtg_dfc"
    if year >= 2024:
        return "mtg_play"
    return "mtg_mythic"


def mtg_pack_pricing(set_obj: dict):
    stype = set_obj.get("set_type", "expansion")
    code = set_obj.get("code", "")
    year = int((set_obj.get("released_at") or "2024")[:4])
    if code in ("lea", "leb"):
        return (4.00, 1.90)
    if stype == "masters":
        return (11.00, 5.40)
    if code in ("mh1", "mh2", "mh3", "cmm"):
        return (9.50, 4.65)
    if code in ("ltr", "fin"):
        return (6.50, 3.15)
    if year >= 2024:
        return (5.50, 2.65)
    if year >= 2015:
        return (4.50, 2.20)
    return (3.50, 1.70)


def mtg_color_code(card: dict) -> str:
    tline = card.get("type_line") or ""
    colors = card.get("colors")
    if colors is None:
        faces = card.get("card_faces") or []
        cset = []
        for fc in faces:
            for c in fc.get("colors") or []:
                if c not in cset:
                    cset.append(c)
        colors = cset
    if "Land" in tline and not colors:
        return "mL"
    if len(colors) >= 2:
        return "mM"
    if len(colors) == 1 and colors[0] in ("W", "U", "B", "R", "G"):
        return "m" + colors[0]
    return "mA"


def mtg_rarity_code(rar: str) -> str:
    return {
        "common": "C", "uncommon": "U", "rare": "R",
        "mythic": "M", "special": "S", "bonus": "S"
    }.get(rar, "C")


def compact_mana_cost(raw_cost: str) -> str:
    if not raw_cost:
        return ""
    front = raw_cost.split("//")[0].strip()
    syms = re.findall(r"\{([^}]+)\}", front)
    out = []
    for s in syms:
        if "/" in s:
            out.append(f"({s})")
        else:
            out.append(s)
    return "".join(out)


def parse_pt_value(raw, cmc: int, is_tou: bool = False) -> int:
    if raw is None:
        return 0
    s = str(raw).strip()
    if re.match(r"^-?\d+$", s):
        return max(0, min(20, int(s)))
    m = re.match(r"^(\d+)\+\*$", s)
    if m:
        return max(1, min(10, int(m.group(1)) + max(1, cmc // 2)))
    base = max(1, min(6, cmc - (0 if is_tou else 1)))
    return max(1, base)


def mtg_extract_play_data(card: dict) -> list:
    """
    Returns compact 7-element play array for Draft & Sweet-Spot Battle Arena:
    [cmc, costStr, cat, pow, tou, kwMask, fxTag]
    """
    faces = card.get("card_faces") or []
    front = faces[0] if faces else card

    tline = front.get("type_line") or card.get("type_line") or ""
    raw_cost = front.get("mana_cost") if front.get("mana_cost") is not None else (card.get("mana_cost") or "")
    oracle = front.get("oracle_text") if front.get("oracle_text") is not None else (card.get("oracle_text") or "")
    ol = oracle.lower()
    cmc = int(round(safe_float(card.get("cmc"), 0.0)))

    # Card category
    if "Basic" in tline and "Land" in tline:
        cat = "BL"
        cmc = 0
    elif "Land" in tline:
        cat = "LA"
        cmc = 0
    elif "Creature" in tline:
        cat = "CR"
    elif "Planeswalker" in tline:
        cat = "PW"
    elif "Instant" in tline:
        cat = "IN"
    elif "Sorcery" in tline:
        cat = "SO"
    elif "Enchantment" in tline:
        cat = "EN"
    elif "Artifact" in tline:
        cat = "AR"
    else:
        cat = "SO"

    cost_str = "" if cat in ("BL", "LA") else compact_mana_cost(raw_cost)

    # Power / Toughness (or starting Loyalty for Planeswalkers)
    pw_pow = 0
    pw_tou = 0
    if cat == "CR":
        raw_p = front.get("power") if front.get("power") is not None else card.get("power")
        raw_t = front.get("toughness") if front.get("toughness") is not None else card.get("toughness")
        pw_pow = parse_pt_value(raw_p, cmc, is_tou=False)
        pw_tou = max(1, parse_pt_value(raw_t, cmc, is_tou=True))
    elif cat == "PW":
        loy = front.get("loyalty") if front.get("loyalty") is not None else card.get("loyalty")
        pw_tou = max(2, min(10, int(loy) if str(loy or "").isdigit() else 4))

    # Evergreen keyword bitmask (check root keywords array + front oracle text)
    kw_mask = 0
    for kw in card.get("keywords") or []:
        bit = MTG_KW_BITS.get(str(kw).lower())
        if bit:
            kw_mask |= bit
    if cat == "CR":
        for kw_name, bit in MTG_KW_BITS.items():
            if re.search(rf"(?:^|[,;\n])\s*{re.escape(kw_name)}(?:\b|$)", ol):
                kw_mask |= bit

    fx = parse_mtg_effect(cat, cmc, tline, oracle, ol, card.get("produced_mana") or [])
    return [cmc, cost_str, cat, pw_pow, pw_tou, kw_mask, fx]


def parse_mtg_effect(cat: str, cmc: int, tline: str, oracle: str, ol: str, produced_mana: list) -> str:
    # 1. Lands -> track produced mana colors
    if cat in ("BL", "LA"):
        cols = [c for c in produced_mana if c in ("W", "U", "B", "R", "G")]
        if not cols:
            if "any color" in ol:
                cols = ["W", "U", "B", "R", "G"]
            else:
                for sub, col in (("Plains", "W"), ("Island", "U"), ("Swamp", "B"), ("Mountain", "R"), ("Forest", "G")):
                    if sub in tline and col not in cols:
                        cols.append(col)
                if not cols:
                    for sym in re.findall(r"add [^\n.]*?\{([WUBRG])\}", oracle, re.I):
                        c = sym.upper()
                        if c not in cols:
                            cols.append(c)
        return "mana:" + ("".join(cols) if cols else "C")

    # 2. Artifacts / Mana rocks / Equipment
    if cat == "AR":
        if "equip" in ol:
            m = re.search(r"equipped creature gets ([+-]\d+)/([+-]\d+)", ol)
            if m:
                return f"pump:{int(m.group(1))}:{int(m.group(2))}"
            return "pump:1:1"
        if re.search(r"add \{[wubrgc]\}\{[wubrgc]\}\{[wubrgc]\}", ol) or "add three mana" in ol:
            return "mana:3"
        if re.search(r"add \{c\}\{c\}", ol) or "add two mana" in ol:
            return "mana:2"
        if "add " in ol and ("mana" in ol or re.search(r"add \{[wubrgc]\}", ol)):
            return "mana:1"

    # 3. Enchantments: Anthems & Auras
    if cat == "EN":
        m_anth = re.search(r"creatures you control get \+(\d+)/\+(\d+)", ol)
        if m_anth:
            return f"anthem:{int(m_anth.group(1))}:{int(m_anth.group(2))}"
        if "aura" in tline.lower():
            m_aura = re.search(r"enchanted creature gets ([+-]\d+)/([+-]\d+)", ol)
            if m_aura:
                p, t = int(m_aura.group(1)), int(m_aura.group(2))
                if p < 0 or t < 0:
                    return f"debuff:{abs(t)}"
                return f"pump:{p}:{t}"
            if "can't attack" in ol or "doesn't untap" in ol:
                return "kill"

    # 4. Creatures: ETB triggers & mana dorks
    if cat == "CR":
        if re.search(r"\{t\}:\s*add ", ol):
            cols = [c for c in produced_mana if c in ("W", "U", "B", "R", "G")]
            return "mana:" + (cols[0] if cols else "1")
        if "enters" in ol:
            m_dmg = re.search(r"enters[^.]*deals (\d+) damage", ol)
            if m_dmg:
                return f"etb_dmg:{min(8, int(m_dmg.group(1)))}"
            if re.search(r"enters[^.]*(destroy|exile) target (?:[^.\n]{0,38}\b)?creature", ol):
                return "etb_kill"
            if re.search(r"enters[^.]*return target creature[^.]*to its owner", ol):
                return "etb_bounce"
            m_draw = re.search(r"enters[^.]*draw (a|\d+|two|three) card", ol)
            if m_draw:
                return f"etb_draw:{min(3, parse_small_num(m_draw.group(1), 1))}"
            m_tok = re.search(r"enters[^.]*create (a|an|one|two|three|\d+) (\d+)/(\d+)", ol)
            if m_tok:
                return f"etb_tok:{min(4, parse_small_num(m_tok.group(1), 1))}:{m_tok.group(2)}:{m_tok.group(3)}"
            m_gain = re.search(r"enters[^.]*you gain (\d+) life", ol)
            if m_gain:
                return f"etb_gain:{min(8, int(m_gain.group(1)))}"
            m_pump = re.search(r"enters[^.]*gets \+(\d+)/\+(\d+)", ol)
            if m_pump:
                return f"etb_pump:{min(5, int(m_pump.group(1)))}:{min(5, int(m_pump.group(2)))}"
        if re.search(r":\s*[^\n.]*gets \+1/\+0", ol):
            return "pump:1:0"
        return ""

    # 5. Planeswalkers
    if cat == "PW":
        if "draw" in ol:
            return "pw_draw"
        if "destroy" in ol or "exile target" in ol or "deals " in ol or "sacrifices a creature" in ol:
            return "pw_kill"
        if "create " in ol:
            return "pw_tok"
        return "pw_pump"

    # 6. Instants, Sorceries & remaining Non-Creature Spells
    if re.search(r"(destroy|exile) all creatures", ol):
        return "wipe"
    m_all_dmg = re.search(r"deals (\d+) damage to each creature", ol)
    if m_all_dmg:
        return f"wipe:{min(8, int(m_all_dmg.group(1)))}"

    # Hard creature removal (Terror, Doom Blade, Swords to Plowshares, Diabolic Edict, etc.)
    if re.search(r"(destroy|exile) target (?:[^.\n]{0,38}\b)?creature", ol) or re.search(r"target (?:opponent|player) sacrifices a creature", ol):
        return "kill"

    # Debuff removal (-N/-N)
    m_deb = re.search(r"target creature gets -(\d+)/-(\d+)", ol)
    if m_deb:
        return f"debuff:{min(10, int(m_deb.group(2)))}"

    # Bounce
    if re.search(r"return target (?:nonland )?(?:creature|permanent)[^.]*to its owner", ol):
        return "bounce"

    # Counterspell
    if "counter target" in ol and "spell" in ol:
        return "counter"

    # Drain life
    m_drn = re.search(r"loses (\d+) life and you gain (\d+) life", ol)
    if m_drn:
        return f"drain:{min(10, int(m_drn.group(1)))}"

    # Direct damage (fixed or X)
    m_dmg = re.search(r"deals (\d+) damage to (?:any target|target creature or planeswalker|target creature|target opponent|target player)", ol)
    if m_dmg:
        amt = min(12, int(m_dmg.group(1)))
        if "target creature" in ol and "any target" not in ol and "player" not in ol and "opponent" not in ol:
            return f"dmgc:{amt}"
        return f"dmg:{amt}"
    if re.search(r"deals x damage", ol):
        return "dmg:X"

    # Token makers
    m_tok = re.search(r"create (a|an|one|two|three|four|\d+) (\d+)/(\d+)", ol)
    if m_tok:
        cnt = min(5, parse_small_num(m_tok.group(1), 1))
        return f"tok:{cnt}:{m_tok.group(2)}:{m_tok.group(3)}"

    # Pump spells (+P/+T)
    m_pump = re.search(r"target creature gets \+(\d+)/\+(\d+)", ol)
    if m_pump:
        return f"pump:{min(10, int(m_pump.group(1)))}:{min(10, int(m_pump.group(2)))}"

    # Card draw
    m_draw = re.search(r"draw (a|one|two|three|four|\d+) card", ol)
    if m_draw:
        return f"draw:{min(4, parse_small_num(m_draw.group(1), 1))}"

    # Discard
    m_disc = re.search(r"discards? (a|one|two|three|\d+) card", ol)
    if m_disc:
        return f"discard:{min(3, parse_small_num(m_disc.group(1), 1))}"

    # Land ramp / mana rituals
    if "search your library for" in ol and "land" in ol:
        return "ramp:1"
    if re.search(r"add \{[wubrgc]\}\{[wubrgc]\}\{[wubrgc]\}", ol):
        return "mana:3"

    # Tap / freeze creatures
    if re.search(r"tap (?:up to )?(two|three|\d+|target) creature", ol):
        return "tap:2" if ("two" in ol or "up to" in ol) else "tap:1"

    # Life gain
    m_gain = re.search(r"you gain (\d+) life", ol)
    if m_gain:
        return f"gain:{min(12, int(m_gain.group(1)))}"

    return ""


def mtg_extract_image_ref(card: dict):
    """
    Extract Scryfall WebP image reference using ONLY image_uris.thumb (146x204 WebP)
    and image_uris.grid (488x680 WebP), falling back to card_faces[0].image_uris
    for double-faced cards. Never uses deprecated JPEG keys or PNG hotlinks.
    Returns compact "sf:<rel>" when thumb and grid share the same path,
    or [thumb_url, grid_url] if paths/hosts differ, or None if unavailable.
    """
    uris = card.get("image_uris") or {}
    thumb = uris.get("thumb")
    grid = uris.get("grid")
    if not thumb and not grid:
        faces = card.get("card_faces") or []
        if faces and isinstance(faces[0], dict):
            f_uris = faces[0].get("image_uris") or {}
            thumb = f_uris.get("thumb")
            grid = f_uris.get("grid")
    if not thumb and not grid:
        return None
    if (
        isinstance(thumb, str)
        and isinstance(grid, str)
        and thumb.startswith(SCRYFALL_THUMB_PREFIX)
        and grid.startswith(SCRYFALL_GRID_PREFIX)
    ):
        t_rel = thumb[len(SCRYFALL_THUMB_PREFIX):]
        g_rel = grid[len(SCRYFALL_GRID_PREFIX):]
        if t_rel and t_rel == g_rel:
            return "sf:" + t_rel
    t_out = thumb or grid
    g_out = grid or thumb
    if isinstance(t_out, str) and isinstance(g_out, str):
        return [t_out, g_out]
    return None


def build_mtg(tmp_dir: Path):
    print("Fetching Scryfall sets...")
    sets_resp = fetch_json("https://api.scryfall.com/sets")
    allowed = {}
    for s in sets_resp.get("data", []):
        code = (s.get("code") or "").lower()
        rdate = s.get("released_at") or ""
        if not code or not rdate or rdate > TODAY:
            continue
        if s.get("digital"):
            continue
        if s.get("set_type") not in ("core", "expansion", "masters", "draft_innovation"):
            continue
        if s.get("parent_set_code"):
            continue
        if s.get("card_count", 0) < 50:
            continue
        if code in MTG_SKIP_CODES:
            continue
        allowed[code] = s

    print(f"Selected {len(allowed)} MTG sets. Fetching Scryfall bulk metadata...")
    bulk_resp = fetch_json("https://api.scryfall.com/bulk-data")
    bulk_item = next((b for b in bulk_resp.get("data", []) if b.get("type") == "default_cards"), None)
    if not bulk_item:
        raise RuntimeError("Could not locate Scryfall default_cards bulk export")
    dl_url = bulk_item.get("jsonl_download_uri") or bulk_item.get("download_uri")
    is_gz = dl_url.endswith(".gz")
    bulk_path = tmp_dir / ("default_cards.jsonl.gz" if is_gz else "default_cards.json")

    print(f"Downloading Scryfall bulk cards ({dl_url})...")
    download_file(dl_url, bulk_path)

    cards_by_set = {c: {} for c in allowed}
    skip_layouts = {
        "token", "double_faced_token", "emblem", "art_series",
        "planar", "scheme", "vanguard", "memorabilia"
    }

    def ingest_card(card: dict):
        code = (card.get("set") or "").lower()
        if code not in cards_by_set:
            return
        if card.get("digital") or card.get("lang") != "en":
            return
        if card.get("layout") in skip_layouts:
            return
        if card.get("promo") or card.get("variation"):
            return
        cnum = str(card.get("collector_number") or "").strip()
        if not cnum or cnum.endswith(("★", "†", "s", "p")):
            return
        if cnum in cards_by_set[code]:
            return
        rar = mtg_rarity_code(card.get("rarity", "common"))
        col = mtg_color_code(card)
        prices = card.get("prices") or {}
        usd = safe_float(prices.get("usd"))
        usd_f = safe_float(prices.get("usd_foil")) or safe_float(prices.get("usd_etched"))
        if usd <= 0:
            if usd_f > 0:
                usd = round(max(0.15, usd_f * 0.55), 2)
            else:
                u = det_unit(f"mtg_{code}_{cnum}_{card.get('name', '')}")
                base_map = {
                    "C": 0.12 + u * 0.25,
                    "U": 0.25 + u * 0.55,
                    "R": 0.75 + u * 2.40,
                    "M": 2.50 + u * 7.50,
                    "S": 1.80 + u * 5.00,
                }
                usd = round(base_map.get(rar, 0.20), 2)
        usd = round(max(0.10, usd), 2)
        foil_val = round(max(usd * 1.15, usd_f), 2) if (usd_f > 0 and not allowed[code].get("nonfoil_only")) else 0
        play_arr = mtg_extract_play_data(card)
        # Index 0..6 match v2.2–v5.0 contract; optional Index 7 adds compact Scryfall WebP ref!
        row = [cnum, card.get("name", "Unknown"), rar, col, usd, foil_val, play_arr]
        img_ref = mtg_extract_image_ref(card)
        if img_ref:
            row.append(img_ref)
        cards_by_set[code][cnum] = row

    print("Streaming Scryfall bulk file...")
    if is_gz:
        with gzip.open(bulk_path, "rt", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line:
                    ingest_card(json.loads(line))
    else:
        with open(bulk_path, "r", encoding="utf-8") as fh:
            for card in json.load(fh):
                ingest_card(card)

    set_entries = []
    chase_entries = []

    for code, s in allowed.items():
        raw_cards = list(cards_by_set[code].values())
        if len(raw_cards) < 40:
            continue
        raw_cards.sort(key=lambda x: sort_num_key(x[0]))
        sid = f"mtg_{code}"
        rdate = s["released_at"]
        year = int(rdate[:4])
        era = mtg_era(s)
        pp, pc = mtg_pack_pricing(s)
        a1, a2 = MTG_ACCENTS.get(s["set_type"], ("#7c3aed", "#f59e0b"))
        has_foil = (not s.get("nonfoil_only")) and era != "mtg_early"
        has_col = (rdate >= "2019-10-01") and s["set_type"] in (
            "core", "expansion", "masters", "draft_innovation"
        )
        series = s.get("block") or (
            "Masters & Remastered" if s["set_type"] == "masters"
            else "Core Sets" if s["set_type"] == "core"
            else "Tentpole & Modern Horizons" if s["set_type"] == "draft_innovation"
            else f"{year} Expansions"
        )
        short = s["name"]
        if len(short) > 22:
            short = (
                short.replace("Magic: The Gathering—", "")
                .replace("Magic: The Gathering ", "")
                .replace("The Lord of the Rings: ", "LOTR: ")
                .replace("Limited Edition ", "")
            )
            if len(short) > 24:
                short = short[:22].rstrip() + "…"

        with open(SETS_DIR / f"{sid}.json", "w", encoding="utf-8") as out:
            json.dump(raw_cards, out, separators=(",", ":"), ensure_ascii=False)

        set_entries.append({
            "id": sid,
            "game": "mtg",
            "code": code.upper(),
            "name": s["name"],
            "short": short,
            "year": year,
            "date": rdate,
            "series": series,
            "era": era,
            "count": len(raw_cards),
            "packPrice": pp,
            "packCost": pc,
            "hasFoil": has_foil,
            "hasCol": has_col,
            "accent": a1,
            "accent2": a2,
        })

        for c in raw_cards:
            if c[4] >= 12.0:
                chase_entries.append([sid, c[0], c[1], c[2], c[3], c[4]])

    print(f"Built {len(set_entries)} MTG sets with combat & draft stats.")
    return set_entries, chase_entries


# =====================================================================
# 2. POKÉMON TCG (PokemonTCG/pokemon-tcg-data)
# =====================================================================
def pk_normalize_rarity(raw_rar: str, era: str, name: str) -> str:
    r = (raw_rar or "Common").lower()
    nl = name.lower()
    if "gold star" in nl or "★" in name or "star" in r:
        return "GS"
    if "shining" in r or (nl.startswith("shining ") and "holo" in r):
        return "SH"
    if "hyper" in r or "gold" in r or "secret" in r:
        return "HR"
    if "special illustration" in r:
        return "SIR"
    if "illustration rare" in r or "trainer gallery" in r:
        return "IR"
    if "ace spec" in r:
        return "ACE"
    if "rainbow" in r:
        return "RR_SWSH"
    if "amazing" in r or "radiant" in r or "shiny" in r:
        return "IR"
    if any(k in r for k in (
        "ultra", "full art", "vmax", "vstar", "gx",
        "tag team", "prime", "legend", "lv.x", "break"
    )):
        return "UR"
    if "double rare" in r or "rare ex" in r or "rare v" in r:
        return "RR"
    if "holo" in r:
        return "H"
    if "rare" in r:
        return "R"
    if "uncommon" in r:
        return "U"
    return "C"


def pk_era(series: str, year: int) -> str:
    s = (series or "").lower()
    if "base" in s or "gym" in s or "neo" in s or year <= 2001:
        return "pk_wotc"
    if "e-card" in s or s == "ex" or year <= 2006:
        return "pk_ex"
    if "diamond" in s or "platinum" in s or "heartgold" in s or year <= 2010:
        return "pk_dp"
    if "black & white" in s or "xy" in s or year <= 2016:
        return "pk_xy"
    if "sun & moon" in s or year <= 2019:
        return "pk_sm"
    if "sword & shield" in s or year <= 2022:
        return "pk_swsh"
    return "pk_sv"


def pk_organic_price(set_id: str, num: str, name: str, rar: str, era: str, year: int) -> float:
    u = det_unit(f"pk_{set_id}_{num}_{name}")
    era_mult = {
        "pk_wotc": 2.4 if year <= 2000 else 2.1,
        "pk_ex": 2.0,
        "pk_dp": 1.65,
        "pk_xy": 1.35,
        "pk_sm": 1.45,
        "pk_swsh": 1.15,
        "pk_sv": 1.0,
    }.get(era, 1.0)

    rar_ranges = {
        "C": (0.12, 0.34),
        "U": (0.24, 0.62),
        "R": (0.55, 1.85),
        "H": (1.10, 4.80) if era not in ("pk_wotc", "pk_ex") else (9.00, 32.00),
        "RR": (2.20, 7.50),
        "ACE": (2.00, 6.50),
        "IR": (6.50, 26.00),
        "UR": (7.00, 28.00),
        "RR_SWSH": (12.00, 36.00),
        "HR": (14.00, 48.00),
        "SIR": (34.00, 145.00),
        "SH": (45.00, 165.00),
        "GS": (95.00, 340.00),
    }
    lo, hi = rar_ranges.get(rar, (0.15, 0.40))
    val = (lo + (u ** 1.35) * (hi - lo)) * era_mult

    nl = name.lower()
    boost = 1.0
    for kw, mult in PK_ICON_BOOSTS.items():
        if kw in nl:
            boost = max(boost, mult)
    if boost > 1.0:
        eff = 1.0 + (boost - 1.0) * (0.45 if rar in ("C", "U") else 1.0)
        val *= eff

    return round(max(0.10, min(950.0, val)), 2)


def norm_tcgdex_key(val: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", str(val or "").lower())


def norm_pk_card_num(num: str) -> str:
    s = str(num or "").strip().lower()
    m = re.match(r"^([a-z]*)0*(\d+)(.*)$", s)
    if m:
        return f"{m.group(1)}{int(m.group(2))}{m.group(3)}"
    return s


def tcgdex_compact_image_ref(raw_image: str):
    """
    Convert a TCGdex card base image URL (e.g. 'https://assets.tcgdex.net/en/base/base1/4')
    into compact 'td:<rel>' so the client appends '/low.webp' or '/high.webp'.
    """
    if not isinstance(raw_image, str):
        return None
    base = raw_image.strip().rstrip("/")
    if not base:
        return None
    base = re.sub(r"/(?:low|high)\.(?:webp|png|jpg)$", "", base, flags=re.I)
    if base.startswith(TCGDEX_ASSET_PREFIX):
        rel = base[len(TCGDEX_ASSET_PREFIX):].strip("/")
        return ("td:" + rel) if rel else None
    if base.startswith("https://") or base.startswith("http://"):
        return base
    return None


def fetch_tcgdex_lookup():
    """
    Fetch English set and card image mappings from TCGdex v2 API (2 lightweight requests).
    Returns a lookup dict or empty structure if offline/unavailable.
    """
    lookup = {"sets_by_id": {}, "sets_by_name": {}, "cards_by_set": {}}
    try:
        print("Fetching TCGdex English sets & card image index...")
        td_sets = fetch_json(f"{TCGDEX_API_BASE}/sets")
        td_cards = fetch_json(f"{TCGDEX_API_BASE}/cards")
    except Exception as exc:
        print(f"Warning: TCGdex API unreachable ({exc}); Pokémon cards will use CSS fallback.")
        return lookup

    for s in td_sets or []:
        sid = str(s.get("id") or "").strip()
        if not sid:
            continue
        lookup["sets_by_id"][sid.lower()] = sid
        nname = norm_tcgdex_key(s.get("name") or "")
        if nname:
            lookup["sets_by_name"].setdefault(nname, []).append(sid)

    for c in td_cards or []:
        img_ref = tcgdex_compact_image_ref(c.get("image") or "")
        if not img_ref:
            continue
        cid = str(c.get("id") or "").strip()
        local_id = str(c.get("localId") or "").strip()
        cname = str(c.get("name") or "").strip()
        td_sid = None
        if "-" in cid:
            cand = cid.rsplit("-", 1)[0]
            td_sid = lookup["sets_by_id"].get(cand.lower(), cand)
        elif img_ref.startswith("td:"):
            parts = img_ref[3:].split("/")
            if len(parts) >= 4:
                td_sid = lookup["sets_by_id"].get(parts[2].lower(), parts[2])
        if not td_sid:
            continue
        bucket = lookup["cards_by_set"].setdefault(td_sid, {"exact": {}, "norm": {}, "name": {}, "name_dups": set()})
        if local_id:
            bucket["exact"].setdefault(local_id, img_ref)
            bucket["norm"].setdefault(norm_pk_card_num(local_id), img_ref)
        nkey = norm_tcgdex_key(cname)
        if nkey:
            if nkey in bucket["name"]:
                bucket["name_dups"].add(nkey)
            else:
                bucket["name"][nkey] = img_ref

    print(f"Indexed {len(lookup['cards_by_set'])} TCGdex English sets.")
    return lookup


PK_TCGDEX_SET_ALIASES = {
    "base6": "lc",
    "ex1": "ex1",
    "cel25": "cel25",
    "cel25c": "cel25",
    "zsv10pt5": "sv10.5b",
    "rsv10pt5": "sv10.5w",
}


def resolve_tcgdex_set_id(raw_id: str, set_name: str, lookup: dict):
    sets_by_id = lookup.get("sets_by_id") or {}
    sets_by_name = lookup.get("sets_by_name") or {}
    rid = str(raw_id or "").strip().lower()

    candidates = [rid]
    if rid in PK_TCGDEX_SET_ALIASES:
        candidates.append(PK_TCGDEX_SET_ALIASES[rid])
    if "pt" in rid:
        candidates.append(rid.replace("pt", "."))
    # Zero-pad single-digit set numbers (e.g. sv1 -> sv01, sv3pt5 -> sv03.5, me1 -> me01)
    m_pad = re.match(r"^([a-z]+)(\d)(?:pt(\d+)|\.(\d+))?$", rid)
    if m_pad:
        pref, d1, dec1, dec2 = m_pad.groups()
        dec = dec1 or dec2
        candidates.append(f"{pref}0{d1}.{dec}" if dec else f"{pref}0{d1}")
    # Special half-sets like swsh45 -> swsh4.5, sm35 -> sm3.5, sm115 -> sm11.5
    m_half = re.match(r"^(sm|swsh|xy|bw|sv|me)(\d+)(5)$", rid)
    if m_half:
        pref, major, minor = m_half.groups()
        candidates.append(f"{pref}{major}.{minor}")
        if len(major) == 1:
            candidates.append(f"{pref}0{major}.{minor}")

    for cand in candidates:
        if cand in sets_by_id:
            return sets_by_id[cand]

    nname = norm_tcgdex_key(set_name)
    for nm in (nname, nname + "set" if nname == "base" else ""):
        if nm and nm in sets_by_name and sets_by_name[nm]:
            return sets_by_name[nm][0]
    return None


def lookup_tcgdex_card_image(td_sid: str, cnum: str, cname: str, lookup: dict):
    if not td_sid:
        return None
    bucket = (lookup.get("cards_by_set") or {}).get(td_sid)
    if not bucket:
        return None
    if cnum in bucket["exact"]:
        return bucket["exact"][cnum]
    nc = norm_pk_card_num(cnum)
    if nc in bucket["norm"]:
        return bucket["norm"][nc]
    nk = norm_tcgdex_key(cname)
    if nk and nk in bucket["name"] and nk not in bucket["name_dups"]:
        return bucket["name"][nk]
    return None


def build_pokemon(tmp_dir: Path):
    tcgdex_lookup = fetch_tcgdex_lookup()
    repo_dir = tmp_dir / "pokemon-tcg-data"
    print("Cloning PokemonTCG/pokemon-tcg-data...")
    subprocess.run(
        [
            "git", "clone", "--depth", "1",
            "https://github.com/PokemonTCG/pokemon-tcg-data.git",
            str(repo_dir),
        ],
        check=True,
    )
    sets_json = json.loads((repo_dir / "sets" / "en.json").read_text(encoding="utf-8"))
    cards_root = repo_dir / "cards" / "en"

    set_entries = []
    chase_entries = []
    mapped_imgs = 0
    total_pk_cards = 0

    skip_name_terms = (
        "promo", "mcdonald", "trainer kit", "deck", "energy", "futsal",
        "pop series", "trick or trade", "prize pack", "world championship",
        "my first battle"
    )

    for s in sets_json:
        raw_id = s["id"]
        name = s.get("name", "")
        nl = name.lower()
        series = s.get("series", "Other")
        rdate_raw = (s.get("releaseDate") or "").replace("/", "-")
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", rdate_raw):
            continue
        if rdate_raw > TODAY:
            continue
        if series in ("POP", "NP"):
            continue
        if any(term in nl for term in skip_name_terms):
            continue
        if raw_id.startswith(("mcd", "pop", "tk", "bp", "fut", "ru1", "si1")):
            continue
        if s.get("total", 0) < 25 and raw_id != "cel25":
            continue

        cfile = cards_root / f"{raw_id}.json"
        if not cfile.exists():
            continue
        raw_list = json.loads(cfile.read_text(encoding="utf-8"))
        if len(raw_list) < 20:
            continue

        year = int(rdate_raw[:4])
        era = pk_era(series, year)
        has_rev = (rdate_raw >= "2002-05-01") or (raw_id == "base6")
        td_sid = resolve_tcgdex_set_id(raw_id, name, tcgdex_lookup)

        cards_out = []
        seen_nums = set()
        for card in raw_list:
            cnum = str(card.get("number") or "").strip()
            if not cnum or cnum in seen_nums:
                continue
            seen_nums.add(cnum)
            cname = card.get("name", "Unknown")
            supertype = card.get("supertype", "Pokémon")
            if supertype == "Trainer":
                tcode = "T"
            elif supertype == "Energy":
                tcode = "E"
            else:
                types = card.get("types") or ["Colorless"]
                tcode = PK_TYPE_MAP.get(types[0], "C")
            rar = pk_normalize_rarity(card.get("rarity", "Common"), era, cname)
            price = pk_organic_price(raw_id, cnum, cname, rar, era, year)
            entry = [cnum, cname, rar, tcode, price]
            if has_rev and rar in ("C", "U", "R", "H"):
                rmult = 2.35 if rar == "C" else 2.05 if rar == "U" else 1.85 if rar == "R" else 1.65
                entry.append(round(max(0.40, price * rmult), 2))
            img_ref = lookup_tcgdex_card_image(td_sid, cnum, cname, tcgdex_lookup)
            if img_ref:
                if len(entry) == 5:
                    entry.append(0)
                entry.append(img_ref)
                mapped_imgs += 1
            total_pk_cards += 1
            cards_out.append(entry)

        cards_out.sort(key=lambda x: sort_num_key(x[0]))
        sid = f"pk_{raw_id}"
        a1, a2 = PK_SERIES_ACCENTS.get(series, ("#e11d48", "#f59e0b"))
        pp = 5.00 if year >= 2023 else 4.50 if year >= 2017 else 4.00 if year >= 2007 else 3.50
        pc = round(pp * 0.48, 2)
        short = name if len(name) <= 22 else name[:20].rstrip() + "…"

        with open(SETS_DIR / f"{sid}.json", "w", encoding="utf-8") as out:
            json.dump(cards_out, out, separators=(",", ":"), ensure_ascii=False)

        set_entries.append({
            "id": sid,
            "game": "pokemon",
            "code": (s.get("ptcgoCode") or raw_id).upper(),
            "name": name,
            "short": short,
            "year": year,
            "date": rdate_raw,
            "series": series,
            "era": era,
            "count": len(cards_out),
            "packPrice": pp,
            "packCost": pc,
            "hasFoil": has_rev,
            "hasCol": False,
            "accent": a1,
            "accent2": a2,
        })

        for c in cards_out:
            if c[4] >= 18.0:
                chase_entries.append([sid, c[0], c[1], c[2], c[3], c[4]])

    print(f"Built {len(set_entries)} Pokémon sets ({mapped_imgs:,}/{total_pk_cards:,} cards mapped to TCGdex art).")
    return set_entries, chase_entries


def run_sample_verification():
    """Verify v5.1 image extraction, schema backward-compatibility, and existing data/sets/*.json files."""
    assert HEADERS.get("User-Agent") == "CardShopSimCatalog/5.1", "Unexpected User-Agent"

    # 1. Scryfall single-face WebP compact extraction (thumb + grid only)
    sf_single = {
        "image_uris": {
            "small": "https://cards.scryfall.io/small/front/a/b/deprecated.jpg",
            "png": "https://cards.scryfall.io/png/front/a/b/deprecated.png",
            "thumb": "https://cards.scryfall.io/thumb/front/5/6/56ebc372-aabd-4174-a943-c7bf59e5028d.webp?1783945106",
            "grid": "https://cards.scryfall.io/grid/front/5/6/56ebc372-aabd-4174-a943-c7bf59e5028d.webp?1783945106",
        }
    }
    assert mtg_extract_image_ref(sf_single) == "sf:front/5/6/56ebc372-aabd-4174-a943-c7bf59e5028d.webp?1783945106"

    # 2. Scryfall double-faced card fallback to card_faces[0].image_uris
    sf_dfc = {
        "card_faces": [
            {
                "image_uris": {
                    "thumb": "https://cards.scryfall.io/thumb/front/1/2/dfc-front.webp?1",
                    "grid": "https://cards.scryfall.io/grid/front/1/2/dfc-front.webp?1",
                }
            },
            {
                "image_uris": {
                    "thumb": "https://cards.scryfall.io/thumb/back/1/2/dfc-back.webp?1",
                    "grid": "https://cards.scryfall.io/grid/back/1/2/dfc-back.webp?1",
                }
            },
        ]
    }
    assert mtg_extract_image_ref(sf_dfc) == "sf:front/1/2/dfc-front.webp?1"

    # 3. Deprecated-only JPEG/PNG keys must NEVER be returned
    sf_legacy_only = {
        "image_uris": {
            "small": "https://cards.scryfall.io/small/front/a/b/old.jpg",
            "large": "https://cards.scryfall.io/large/front/a/b/old.jpg",
            "border_crop": "https://cards.scryfall.io/border_crop/front/a/b/old.jpg",
            "png": "https://cards.scryfall.io/png/front/a/b/old.png",
        }
    }
    assert mtg_extract_image_ref(sf_legacy_only) is None

    # 4. TCGdex compact encoding & set resolution
    assert tcgdex_compact_image_ref("https://assets.tcgdex.net/en/base/base1/4") == "td:en/base/base1/4"
    mock_td = {
        "sets_by_id": {"base1": "base1", "sv03.5": "sv03.5", "lc": "lc", "swsh4.5": "swsh4.5"},
        "sets_by_name": {"baseset": ["base1"], "scarletviolet151": ["sv03.5"]},
        "cards_by_set": {
            "base1": {
                "exact": {"4": "td:en/base/base1/4"},
                "norm": {"4": "td:en/base/base1/4"},
                "name": {"charizard": "td:en/base/base1/4"},
                "name_dups": set(),
            }
        },
    }
    assert resolve_tcgdex_set_id("base1", "Base", mock_td) == "base1"
    assert resolve_tcgdex_set_id("sv3pt5", "151", mock_td) == "sv03.5"
    assert resolve_tcgdex_set_id("base6", "Legendary Collection", mock_td) == "lc"
    assert resolve_tcgdex_set_id("swsh45", "Shining Fates", mock_td) == "swsh4.5"
    assert lookup_tcgdex_card_image("base1", "004", "Charizard", mock_td) == "td:en/base/base1/4"

    # 5. Live API spot-check if outbound network is available (non-fatal if offline/sandboxed)
    for label, url in (
        ("Scryfall single", "https://api.scryfall.com/cards/blb/2"),
        ("Scryfall DFC", "https://api.scryfall.com/cards/isd/51"),
        ("TCGdex Base Set", f"{TCGDEX_API_BASE}/sets/base1"),
    ):
        try:
            payload = fetch_json(url)
            if label.startswith("Scryfall"):
                ref = mtg_extract_image_ref(payload)
                print(f"  [LIVE] {label}: {payload.get('name')} -> {ref}")
            else:
                cards = payload.get("cards") or []
                sample_c = cards[3] if len(cards) > 3 else (cards[0] if cards else {})
                ref = tcgdex_compact_image_ref(sample_c.get("image") or "")
                print(f"  [LIVE] {label}: {sample_c.get('name')} -> {ref}")
        except Exception as exc:
            print(f"  [OFFLINE/SKIP] {label}: {exc}")

    # 6. Validate all existing data/sets/*.json files load cleanly under v5.1 row parser
    set_files = sorted(SETS_DIR.glob("*.json")) if SETS_DIR.exists() else []
    total_rows = 0
    for sf in set_files:
        rows = json.loads(sf.read_text(encoding="utf-8"))
        assert isinstance(rows, list), f"{sf.name} is not a JSON list"
        for r in rows:
            assert len(r) >= 5, f"Row too short in {sf.name}: {r}"
            _play = r[6] if (len(r) > 6 and isinstance(r[6], list)) else None
            _img = r[7] if len(r) > 7 else (r[6] if (len(r) > 6 and isinstance(r[6], str)) else None)
            if sf.name.startswith("mtg_"):
                assert _play is None or isinstance(_play, list)
            else:
                assert _play is None
            assert _img is None or isinstance(_img, (str, list))
            total_rows += 1
    print(f"SAMPLE OK! Schema assertions passed + {len(set_files)} existing set JSONs ({total_rows:,} rows) validated cleanly.")


def main():
    parser = argparse.ArgumentParser(description="Build Card Shop Sim Pokémon & MTG JSON catalog")
    parser.add_argument("--sample", action="store_true", help="Verify image mapping schema and existing data/sets/*.json without rebuilding data/")
    args = parser.parse_args()
    if args.sample:
        run_sample_verification()
        return

    if SETS_DIR.exists():
        shutil.rmtree(SETS_DIR)
    SETS_DIR.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        mtg_sets, mtg_chases = build_mtg(tmp_path)
        pk_sets, pk_chases = build_pokemon(tmp_path)

    all_sets = sorted(mtg_sets + pk_sets, key=lambda x: (x["date"], x["game"], x["name"]))
    all_chases = sorted(mtg_chases + pk_chases, key=lambda x: -x[5])[:2200]

    total_cards = sum(s["count"] for s in all_sets)
    index_payload = {
        "catalogSchema": 2,
        "mtgPlayStats": True,
        "cardArt": True,
        "builtAt": TODAY,
        "totalSets": len(all_sets),
        "totalCards": total_cards,
        "mtgSets": len(mtg_sets),
        "pkSets": len(pk_sets),
        "sets": all_sets,
    }
    with open(DATA_DIR / "sets_index.json", "w", encoding="utf-8") as f:
        json.dump(index_payload, f, separators=(",", ":"), ensure_ascii=False)
    with open(DATA_DIR / "chase_index.json", "w", encoding="utf-8") as f:
        json.dump(all_chases, f, separators=(",", ":"), ensure_ascii=False)

    print(
        f"DONE! Schema v2 (v5.1 art) | {len(all_sets)} total sets ({len(pk_sets)} Pokémon, {len(mtg_sets)} MTG), "
        f"{total_cards:,} cards (WebP card art + MTG Draft & Combat stats ready)."
    )


if __name__ == "__main__":
    main()
