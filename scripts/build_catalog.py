#!/usr/bin/env python3
"""
Card Shop Sim v2.0 — Full Pokémon & MTG Catalog Builder
Generates compact lazy-loaded JSON files in data/ for GitHub Pages.
Uses only Python stdlib (no pip installs required).
"""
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
    "User-Agent": "CardShopSimCatalogBuilder/2.0 (GitHubPages)",
    "Accept": "application/json",
}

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


# =====================================================================
# 1. MAGIC: THE GATHERING (Scryfall Sets + Default Cards Bulk Export)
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
        return (4.00, 1.90)  # Historical 1993 MSRP; game scales vintage OOP automatically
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
        entry = [cnum, card.get("name", "Unknown"), rar, col, usd]
        if usd_f > 0 and not allowed[code].get("nonfoil_only"):
            entry.append(round(max(usd * 1.15, usd_f), 2))
        cards_by_set[code][cnum] = entry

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

    print(f"Built {len(set_entries)} MTG sets.")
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


def build_pokemon(tmp_dir: Path):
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

    print(f"Built {len(set_entries)} Pokémon sets.")
    return set_entries, chase_entries


def main():
    if DATA_DIR.exists():
        shutil.rmtree(DATA_DIR)
    SETS_DIR.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        mtg_sets, mtg_chases = build_mtg(tmp_path)
        pk_sets, pk_chases = build_pokemon(tmp_path)

    all_sets = sorted(mtg_sets + pk_sets, key=lambda x: (x["date"], x["game"], x["name"]))
    all_chases = sorted(mtg_chases + pk_chases, key=lambda x: -x[5])[:2200]

    total_cards = sum(s["count"] for s in all_sets)
    index_payload = {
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
        f"DONE! {len(all_sets)} total sets ({len(pk_sets)} Pokémon, {len(mtg_sets)} MTG), "
        f"{total_cards:,} cards."
    )


if __name__ == "__main__":
    main()
