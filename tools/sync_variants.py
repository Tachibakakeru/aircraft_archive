"""Refresh family cards from the fleet index. Run --check before release.

Handwritten lineages stay in variants.html. Group IDs, never shared ICAO
codes, select the entries for the additional cards. Every entry needs
exactly one live link, whether it is handwritten or generated.
"""
from collections import Counter
from html import escape
from pathlib import Path
import argparse
import json
import re

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "variants.html"
SECTIONS = {
    "transport": [
        ("Britten-Norman · Islander", "bn2"),
        ("Air Tractor · Firefighter", "at802f fireboss"),
        ("Sukhoi · Superjet", "ssj100"),
        ("Tupolev · Tu-204 / 214", "tu214"),
        ("Ilyushin · Il-96", "il963"),
        ("NZAero · 750XL", "pac750"),
        ("Embraer · Ipanema", "emb203"),
        ("Saab · Regional", "sf34 sb20"),
        ("Fokker", "f50 f70 f100"),
        ("Embraer · ERJ", "erj135 erj140 erj145"),
        ("Aérospatiale / BAC", "concorde"),
        ("De Havilland Canada · Twin Otter", "dhc6300g dhc6-400"),
        ("Aircraft Industries · L 410", "l410uvp l410ng"),
        ("Cessna · Caravan / SkyCourier", "c208 c208b c408"),
    ],
    "business": [
        ("Piaggio · Avanti", "p180"),
        ("Airbus Corporate Jets", "acj220"),
        ("Gulfstream", "g400 g500 g600 g700 g800"),
        ("Bombardier · Challenger", "cl3500 cl650"),
        ("Bombardier · Global", "global5500 global6500 global7500 global8000"),
        ("Dassault · Falcon", "f2000lxs f900lx f6x f8x f10x"),
        ("Embraer · Phenom / Praetor", "phenom100ex phenom300ev praetor500e praetor600e"),
        ("Honda Aircraft", "hondajet"),
        ("Cirrus · Vision Jet", "visionjet"),
        ("Pilatus · PC-24", "pc24"),
    ],
    "light": [
        ("Cessna · 172 / 182 / 206", "c172 c182 c182t c206"),
        ("Beechcraft · Bonanza / Baron", "bonanza baron"),
        ("Beechcraft · King Air / Denali", "kingair260 kingair360 kingair360er denali"),
        ("Piper · PA-46 / PA-44", "m350 m500 m700 seminole"),
        ("Cirrus · SR", "sr20 sr22 sr22t"),
        ("Diamond Aircraft", "da20 da40 da42 da50 da62"),
        ("Daher · TBM", "tbm910 tbm960"),
        ("Daher · Kodiak", "kodiak100 kodiak900"),
        ("Pilatus · PC-12", "pc12pro"),
        ("Epic Aircraft", "e1000ax"),
        ("Tecnam", "pmentor p2002 p2010 p2006t p2012 p2012stol"),
        ("Aviat · Husky", "husky"),
        ("Flight Design", "fdf2"),
    ],
    "rotor": [
        ("Hélicoptères Guimbal", "cabrig2"),
        ("Airbus Helicopters", "h125 h130 h135 h140 h145 h160 h175 h215 h225"),
        ("Bell / Subaru Bell", "bell505 bell407 bell429 bell412 bell525"),
        ("Leonardo", "aw09 aw109 aw119 heli aw169 aw189"),
        ("Robinson", "r22 r44 r44cadet r66"),
        ("MD Helicopters", "md500e md520n md530f"),
        ("AutoGyro", "calidus"),
        ("Sikorsky", "s92"),
    ],
    "sport": [
        ("ICON Aircraft", "icona5"),
        ("CubCrafters", "xcub carboncub"),
        ("Van's Aircraft", "rv8 rv10 rv14"),
        ("Sling Aircraft", "sling2 slingtsi slinghw"),
        ("Seamax", "seamax"),
        ("JMB Aircraft", "vl3"),
        ("Game Composites", "gb1"),
        ("Stemme", "stemmes12"),
        ("WACO", "ymf5"),
        ("Pipistrel", "velise explorer"),
        ("Extra Aircraft", "extrang"),
        ("Schempp-Hirth", "ventus3 arcus"),
        ("Alexander Schleicher", "as33me"),
    ],
}


def chip(a):
    code = " · ".join(a[key] for key in ("icao", "iata") if a.get(key)) or "—"
    return (f'        <a class="v-chip in" href="viewer.html?model={escape(a["id"])}">'
            f'<span class="v-name">{escape(a["name"])}</span>'
            f'<span class="v-code">{escape(code)}</span></a>')


def render(source, fleet):
    # Keep older authored family notes and unlisted models outside the markers.
    for key, groups in SECTIONS.items():
        begin = f"    <!-- {key}: start -->"
        end = f"    <!-- {key}: end -->"
        prefix, body = source.split(begin)
        _, suffix = body.split(end)
        out = [begin]
        for title, ids in groups:
            out.extend(['    <div class="fam">',
                        f'      <div class="fam-top"><h3 class="fam-name">{escape(title)}</h3></div>',
                        '      <div class="var-chips">'])
            out.extend(chip(fleet[k]) for k in ids.split())
            out.extend(['      </div>', '    </div>'])
        source = prefix + "\n".join(out + [end]) + suffix
    return source


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    source = PAGE.read_text(encoding="utf8")
    rows = json.loads((ROOT / "data/fleet.json").read_bytes())["aircraft"]
    fleet = {a["id"]: a for a in rows}
    if len(rows) != len(fleet):
        raise SystemExit("Duplicate ID in fleet.json")
    page = render(source, fleet)
    links = Counter(re.findall(r'href="viewer\.html\?model=([^"]+)"', page))
    for target in re.findall(r'href="#([^"]+)"', page):
        if page.count(f'id="{target}"') != 1:
            raise SystemExit(f"Broken section link: {target}")
    invalid = {k: links[k] for k in sorted(fleet.keys() | links.keys())
               if links[k] != 1 or k not in fleet}
    if invalid:
        raise SystemExit(f"Expected one family link per fleet ID. Fix markup or SECTIONS: {invalid}")
    if args.check and source != page:
        raise SystemExit("Run python tools/sync_variants.py to refresh the family cards")
    if source != page:
        PAGE.write_bytes(page.encode())
    print(f"Family links: {len(links)}/{len(fleet)} unique")


if __name__ == "__main__":
    main()
